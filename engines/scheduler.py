import threading
import time
import random
from datetime import datetime
from config import Config

class PostingScheduler:
    """Manages continuous posting for all active links"""
    
    def __init__(self, db_manager, social_poster, email_engine, socketio=None):
        self.db = db_manager
        self.poster = social_poster
        self.email_engine = email_engine
        self.socketio = socketio
        self.is_running = False
        self.threads = {}
        self.link_threads = {}
        self.stats = {
            'total_posts': 0,
            'total_emails': 0,
            'start_time': None,
            'errors': 0
        }
    
    def start(self):
        """Start the main scheduling loop"""
        if self.is_running:
            return
        
        self.is_running = True
        self.stats['start_time'] = datetime.now().isoformat()
        
        # Main loop thread
        self.main_thread = threading.Thread(target=self._main_loop, daemon=True)
        self.main_thread.start()
        
        # Email collection thread
        self.email_thread = threading.Thread(target=self._email_collection_loop, daemon=True)
        self.email_thread.start()
        
        self._emit_update('scheduler_started', {'message': 'Scheduler started successfully'})
    
    def stop(self):
        """Stop all posting"""
        self.is_running = False
        self._emit_update('scheduler_stopped', {'message': 'Scheduler stopped'})
    
    def add_link_to_schedule(self, link_id):
        """Add a new link to the posting schedule without stopping others"""
        if link_id not in self.link_threads or not self.link_threads[link_id].get('active'):
            thread = threading.Thread(
                target=self._link_posting_loop, 
                args=(link_id,), 
                daemon=True
            )
            self.link_threads[link_id] = {'thread': thread, 'active': True}
            thread.start()
            self._emit_update('link_added', {'link_id': link_id, 'message': f'Link {link_id} added to schedule'})
    
    def remove_link_from_schedule(self, link_id):
        """Remove a link from posting schedule"""
        if link_id in self.link_threads:
            self.link_threads[link_id]['active'] = False
            self._emit_update('link_removed', {'link_id': link_id})
    
    def _main_loop(self):
        """Main scheduling loop"""
        while self.is_running:
            try:
                # Get all active links
                active_links = self.db.get_active_links()
                
                for link in active_links:
                    link_id = link['id']
                    
                    # Start thread for each link if not already running
                    if link_id not in self.link_threads or not self.link_threads[link_id].get('active'):
                        self.add_link_to_schedule(link_id)
                
                # Check every 30 seconds for new links
                time.sleep(30)
                
            except Exception as e:
                self.stats['errors'] += 1
                self._emit_update('error', {'message': str(e)})
                time.sleep(10)
    
    def _link_posting_loop(self, link_id):
        """Posting loop for a specific link"""
        while self.is_running and self.link_threads.get(link_id, {}).get('active', False):
            try:
                link = self.db.get_link(link_id)
                if not link or link['status'] != 'active':
                    break
                
                link_url = link['url']
                
                # Randomly choose between social post and email
                action = random.choices(
                    ['social_post', 'email_batch'],
                    weights=[0.6, 0.4],
                    k=1
                )[0]
                
                if action == 'social_post':
                    result = self.poster.post_to_platform(link_id, link_url, link.get('title', ''))
                    self.stats['total_posts'] += 1
                    self._emit_update('new_post', result)
                    
                elif action == 'email_batch':
                    region = random.choice(Config.TARGET_REGIONS)
                    results = self.email_engine.send_batch_emails(
                        link_id, link_url, region, batch_size=random.randint(3, 10)
                    )
                    self.stats['total_emails'] += len(results)
                    
                    for r in results:
                        self._emit_update('email_sent', r)
                
                # Send live stats update
                self._send_stats_update()
                
                # Random delay between actions
                delay = random.randint(
                    Config.MIN_POST_INTERVAL, 
                    Config.MAX_POST_INTERVAL
                )
                time.sleep(delay)
                
            except Exception as e:
                self.stats['errors'] += 1
                self._emit_update('error', {'link_id': link_id, 'message': str(e)})
                time.sleep(30)
    
    def _email_collection_loop(self):
        """Periodically collect new emails"""
        while self.is_running:
            try:
                for region in Config.TARGET_REGIONS:
                    if not self.is_running:
                        break
                    
                    emails = self.email_engine.fetch_emails_from_public_sources(
                        region=region, 
                        limit=random.randint(20, 50)
                    )
                    
                    self._emit_update('emails_collected', {
                        'region': region,
                        'count': len(emails),
                        'total_in_db': self.db.get_email_count()
                    })
                    
                    time.sleep(60)  # Wait between regions
                
                # Wait before next collection cycle
                time.sleep(300)
                
            except Exception as e:
                self.stats['errors'] += 1
                time.sleep(60)
    
    def _send_stats_update(self):
        """Send current stats to dashboard"""
        stats = self.db.get_dashboard_stats()
        stats['scheduler'] = self.stats
        stats['active_threads'] = sum(
            1 for t in self.link_threads.values() if t.get('active')
        )
        self._emit_update('stats_update', stats)
    
    def _emit_update(self, event, data):
        """Emit real-time update via SocketIO"""
        if self.socketio:
            try:
                self.socketio.emit(event, data)
            except:
                pass
    
    def get_status(self):
        """Get current scheduler status"""
        return {
            'is_running': self.is_running,
            'stats': self.stats,
            'active_threads': sum(
                1 for t in self.link_threads.values() if t.get('active')
            ),
            'link_threads': {
                k: v.get('active', False) for k, v in self.link_threads.items()
            }
        }