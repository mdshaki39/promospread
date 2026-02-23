import sqlite3
import os
import json
from datetime import datetime, timedelta
from config import Config

class DatabaseManager:
    def __init__(self):
        os.makedirs(os.path.dirname(Config.DATABASE_PATH), exist_ok=True)
        self.db_path = Config.DATABASE_PATH
        self.init_db()
    
    def get_conn(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_db(self):
        conn = self.get_conn()
        cursor = conn.cursor()
        
        # Links table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS links (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT NOT NULL,
                title TEXT,
                description TEXT,
                status TEXT DEFAULT 'active',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                total_posts INTEGER DEFAULT 0,
                total_emails_sent INTEGER DEFAULT 0,
                total_clicks INTEGER DEFAULT 0,
                total_sales INTEGER DEFAULT 0
            )
        ''')
        
        # Posts table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS posts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                link_id INTEGER,
                platform TEXT NOT NULL,
                platform_type TEXT,
                post_url TEXT,
                caption TEXT,
                image_path TEXT,
                region TEXT,
                country TEXT,
                status TEXT DEFAULT 'posted',
                clicks INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (link_id) REFERENCES links(id)
            )
        ''')
        
        # Emails table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS emails_sent (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                link_id INTEGER,
                email_address TEXT,
                subject TEXT,
                status TEXT DEFAULT 'sent',
                opened INTEGER DEFAULT 0,
                clicked INTEGER DEFAULT 0,
                sale_made INTEGER DEFAULT 0,
                sale_amount REAL DEFAULT 0,
                sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                opened_at TIMESTAMP,
                clicked_at TIMESTAMP,
                sale_at TIMESTAMP,
                FOREIGN KEY (link_id) REFERENCES links(id)
            )
        ''')
        
        # Activity log
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS activity_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                link_id INTEGER,
                action TEXT NOT NULL,
                details TEXT,
                platform TEXT,
                region TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (link_id) REFERENCES links(id)
            )
        ''')
        
        # Click tracking
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS click_tracking (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                link_id INTEGER,
                source TEXT,
                platform TEXT,
                ip_address TEXT,
                country TEXT,
                region TEXT,
                user_agent TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (link_id) REFERENCES links(id)
            )
        ''')
        
        # Sales tracking
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sales (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                link_id INTEGER,
                email TEXT,
                source_platform TEXT,
                amount REAL,
                country TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (link_id) REFERENCES links(id)
            )
        ''')
        
        # Email sources
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS email_sources (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                source TEXT,
                country TEXT,
                region TEXT,
                is_active INTEGER DEFAULT 1,
                verified_at TIMESTAMP,
                added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    # ---- Link Operations ----
    def add_link(self, url, title='', description=''):
        conn = self.get_conn()
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO links (url, title, description) VALUES (?, ?, ?)',
            (url, title, description)
        )
        link_id = cursor.lastrowid
        conn.commit()
        conn.close()
        self.log_activity(link_id, 'link_added', f'New link added: {url}')
        return link_id
    
    def get_all_links(self):
        conn = self.get_conn()
        links = conn.execute('SELECT * FROM links ORDER BY created_at DESC').fetchall()
        conn.close()
        return [dict(l) for l in links]
    
    def get_active_links(self):
        conn = self.get_conn()
        links = conn.execute('SELECT * FROM links WHERE status = "active"').fetchall()
        conn.close()
        return [dict(l) for l in links]
    
    def get_link(self, link_id):
        conn = self.get_conn()
        link = conn.execute('SELECT * FROM links WHERE id = ?', (link_id,)).fetchone()
        conn.close()
        return dict(link) if link else None
    
    def update_link_stats(self, link_id):
        conn = self.get_conn()
        posts = conn.execute('SELECT COUNT(*) as c FROM posts WHERE link_id = ?', (link_id,)).fetchone()['c']
        emails = conn.execute('SELECT COUNT(*) as c FROM emails_sent WHERE link_id = ?', (link_id,)).fetchone()['c']
        clicks = conn.execute('SELECT COUNT(*) as c FROM click_tracking WHERE link_id = ?', (link_id,)).fetchone()['c']
        sales = conn.execute('SELECT COUNT(*) as c FROM sales WHERE link_id = ?', (link_id,)).fetchone()['c']
        
        conn.execute('''
            UPDATE links SET total_posts = ?, total_emails_sent = ?, 
            total_clicks = ?, total_sales = ? WHERE id = ?
        ''', (posts, emails, clicks, sales, link_id))
        conn.commit()
        conn.close()
    
    def pause_link(self, link_id):
        conn = self.get_conn()
        conn.execute('UPDATE links SET status = "paused" WHERE id = ?', (link_id,))
        conn.commit()
        conn.close()
    
    def resume_link(self, link_id):
        conn = self.get_conn()
        conn.execute('UPDATE links SET status = "active" WHERE id = ?', (link_id,))
        conn.commit()
        conn.close()
    
    def delete_link(self, link_id):
        conn = self.get_conn()
        conn.execute('UPDATE links SET status = "deleted" WHERE id = ?', (link_id,))
        conn.commit()
        conn.close()
    
    # ---- Post Operations ----
    def add_post(self, link_id, platform, platform_type, post_url, caption, image_path, region, country):
        conn = self.get_conn()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO posts (link_id, platform, platform_type, post_url, caption, image_path, region, country)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (link_id, platform, platform_type, post_url, caption, image_path, region, country))
        post_id = cursor.lastrowid
        conn.commit()
        conn.close()
        self.update_link_stats(link_id)
        return post_id
    
    def get_posts_by_link(self, link_id, limit=100):
        conn = self.get_conn()
        posts = conn.execute(
            'SELECT * FROM posts WHERE link_id = ? ORDER BY created_at DESC LIMIT ?', 
            (link_id, limit)
        ).fetchall()
        conn.close()
        return [dict(p) for p in posts]
    
    def get_recent_posts(self, limit=50):
        conn = self.get_conn()
        posts = conn.execute('''
            SELECT p.*, l.url as link_url, l.title as link_title 
            FROM posts p JOIN links l ON p.link_id = l.id 
            ORDER BY p.created_at DESC LIMIT ?
        ''', (limit,)).fetchall()
        conn.close()
        return [dict(p) for p in posts]
    
    # ---- Email Operations ----
    def add_email_sent(self, link_id, email, subject):
        conn = self.get_conn()
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO emails_sent (link_id, email_address, subject) VALUES (?, ?, ?)',
            (link_id, email, subject)
        )
        email_id = cursor.lastrowid
        conn.commit()
        conn.close()
        self.update_link_stats(link_id)
        return email_id
    
    def record_email_open(self, email_id):
        conn = self.get_conn()
        conn.execute(
            'UPDATE emails_sent SET opened = 1, opened_at = ? WHERE id = ?',
            (datetime.now().isoformat(), email_id)
        )
        conn.commit()
        conn.close()
    
    def record_email_click(self, email_id):
        conn = self.get_conn()
        conn.execute(
            'UPDATE emails_sent SET clicked = 1, clicked_at = ? WHERE id = ?',
            (datetime.now().isoformat(), email_id)
        )
        conn.commit()
        conn.close()
    
    def record_sale(self, link_id, email, source, amount, country):
        conn = self.get_conn()
        conn.execute(
            'INSERT INTO sales (link_id, email, source_platform, amount, country) VALUES (?, ?, ?, ?, ?)',
            (link_id, email, source, amount, country)
        )
        conn.commit()
        conn.close()
        self.update_link_stats(link_id)
    
    def get_emails_by_link(self, link_id, limit=100):
        conn = self.get_conn()
        emails = conn.execute(
            'SELECT * FROM emails_sent WHERE link_id = ? ORDER BY sent_at DESC LIMIT ?',
            (link_id, limit)
        ).fetchall()
        conn.close()
        return [dict(e) for e in emails]
    
    # ---- Email Source Operations ----
    def add_email_source(self, email, source, country='', region=''):
        conn = self.get_conn()
        try:
            conn.execute(
                'INSERT OR IGNORE INTO email_sources (email, source, country, region) VALUES (?, ?, ?, ?)',
                (email, source, country, region)
            )
            conn.commit()
        except:
            pass
        conn.close()
    
    def get_active_emails(self, region=None, limit=100):
        conn = self.get_conn()
        if region:
            emails = conn.execute(
                'SELECT * FROM email_sources WHERE is_active = 1 AND region = ? LIMIT ?',
                (region, limit)
            ).fetchall()
        else:
            emails = conn.execute(
                'SELECT * FROM email_sources WHERE is_active = 1 LIMIT ?',
                (limit,)
            ).fetchall()
        conn.close()
        return [dict(e) for e in emails]
    
    def get_email_count(self):
        conn = self.get_conn()
        count = conn.execute('SELECT COUNT(*) as c FROM email_sources WHERE is_active = 1').fetchone()['c']
        conn.close()
        return count
    
    # ---- Click Tracking ----
    def record_click(self, link_id, source, platform, ip, country, region, user_agent):
        conn = self.get_conn()
        conn.execute('''
            INSERT INTO click_tracking (link_id, source, platform, ip_address, country, region, user_agent)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (link_id, source, platform, ip, country, region, user_agent))
        conn.commit()
        conn.close()
        self.update_link_stats(link_id)
    
    # ---- Activity Log ----
    def log_activity(self, link_id, action, details, platform='', region=''):
        conn = self.get_conn()
        conn.execute(
            'INSERT INTO activity_log (link_id, action, details, platform, region) VALUES (?, ?, ?, ?, ?)',
            (link_id, action, details, platform, region)
        )
        conn.commit()
        conn.close()
    
    def get_activity_log(self, limit=100):
        conn = self.get_conn()
        logs = conn.execute(
            'SELECT * FROM activity_log ORDER BY timestamp DESC LIMIT ?', (limit,)
        ).fetchall()
        conn.close()
        return [dict(l) for l in logs]
    
    def get_activity_by_date(self, date_str):
        conn = self.get_conn()
        logs = conn.execute(
            'SELECT * FROM activity_log WHERE DATE(timestamp) = ? ORDER BY timestamp DESC',
            (date_str,)
        ).fetchall()
        conn.close()
        return [dict(l) for l in logs]
    
    # ---- Dashboard Stats ----
    def get_dashboard_stats(self):
        conn = self.get_conn()
        stats = {
            'total_links': conn.execute('SELECT COUNT(*) as c FROM links WHERE status != "deleted"').fetchone()['c'],
            'active_links': conn.execute('SELECT COUNT(*) as c FROM links WHERE status = "active"').fetchone()['c'],
            'total_posts': conn.execute('SELECT COUNT(*) as c FROM posts').fetchone()['c'],
            'total_emails_sent': conn.execute('SELECT COUNT(*) as c FROM emails_sent').fetchone()['c'],
            'total_clicks': conn.execute('SELECT COUNT(*) as c FROM click_tracking').fetchone()['c'],
            'total_sales': conn.execute('SELECT COUNT(*) as c FROM sales').fetchone()['c'],
            'total_revenue': conn.execute('SELECT COALESCE(SUM(amount), 0) as s FROM sales').fetchone()['s'],
            'emails_in_db': conn.execute('SELECT COUNT(*) as c FROM email_sources WHERE is_active = 1').fetchone()['c'],
            'today_posts': conn.execute('SELECT COUNT(*) as c FROM posts WHERE DATE(created_at) = DATE("now")').fetchone()['c'],
            'today_emails': conn.execute('SELECT COUNT(*) as c FROM emails_sent WHERE DATE(sent_at) = DATE("now")').fetchone()['c'],
            'today_clicks': conn.execute('SELECT COUNT(*) as c FROM click_tracking WHERE DATE(timestamp) = DATE("now")').fetchone()['c'],
            'today_sales': conn.execute('SELECT COUNT(*) as c FROM sales WHERE DATE(timestamp) = DATE("now")').fetchone()['c'],
        }
        
        # Posts by platform
        platform_stats = conn.execute('''
            SELECT platform, COUNT(*) as count FROM posts GROUP BY platform ORDER BY count DESC
        ''').fetchall()
        stats['platform_stats'] = [dict(p) for p in platform_stats]
        
        # Posts by region
        region_stats = conn.execute('''
            SELECT region, COUNT(*) as count FROM posts GROUP BY region ORDER BY count DESC
        ''').fetchall()
        stats['region_stats'] = [dict(r) for r in region_stats]
        
        # Recent activity
        stats['recent_activity'] = self.get_activity_log(20)
        
        # Hourly stats for today
        hourly = conn.execute('''
            SELECT strftime('%H', created_at) as hour, COUNT(*) as count 
            FROM posts WHERE DATE(created_at) = DATE('now') 
            GROUP BY hour ORDER BY hour
        ''').fetchall()
        stats['hourly_posts'] = [dict(h) for h in hourly]
        
        conn.close()
        return stats
    
    def get_history_dates(self):
        conn = self.get_conn()
        dates = conn.execute('''
            SELECT DISTINCT DATE(timestamp) as date, COUNT(*) as events 
            FROM activity_log GROUP BY DATE(timestamp) ORDER BY date DESC
        ''').fetchall()
        conn.close()
        return [dict(d) for d in dates]