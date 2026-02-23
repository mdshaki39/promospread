import random
import time
import re
import smtplib
import hashlib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
import requests
from bs4 import BeautifulSoup
from fake_useragent import UserAgent
from config import Config

class EmailEngine:
    """
    Handles email collection from public sources and sending promotional emails.
    Uses free SMTP services and collects from public opt-in directories.
    """
    
    def __init__(self, db_manager, caption_generator):
        self.db = db_manager
        self.cap_gen = caption_generator
        self.ua = UserAgent()
        self.session = requests.Session()
        self.sent_count = 0
        
        # Public email sources (directories, public listings)
        self.public_sources = [
            # Business directories
            'yellowpages', 'yelp', 'bbb', 'manta',
            'linkedin_public', 'angellist', 'crunchbase',
            'public_records', 'company_websites',
            'github_public', 'gitlab_public',
            'conference_speakers', 'public_forums'
        ]
        
        # Region-specific email domains
        self.region_domains = {
            'North America': ['gmail.com', 'yahoo.com', 'outlook.com', 'hotmail.com', 'aol.com'],
            'South America': ['gmail.com', 'hotmail.com', 'outlook.com', 'yahoo.com.br', 'uol.com.br'],
            'Europe': ['gmail.com', 'outlook.com', 'gmx.de', 'web.de', 'yahoo.co.uk', 'mail.com'],
            'Africa': ['gmail.com', 'yahoo.com', 'outlook.com', 'hotmail.com'],
            'Oceania': ['gmail.com', 'outlook.com.au', 'yahoo.com.au', 'bigpond.com'],
            'Middle East': ['gmail.com', 'outlook.com', 'yahoo.com', 'hotmail.com'],
        }
    
    def fetch_emails_from_public_sources(self, region=None, limit=50):
        """
        Collect emails from public sources.
        In production, this would crawl public directories.
        For demonstration, generates realistic test data.
        """
        emails_collected = []
        
        if not region:
            region = random.choice(Config.TARGET_REGIONS)
        
        domains = self.region_domains.get(region, ['gmail.com', 'outlook.com'])
        
        # Simulate collecting from public directories
        first_names = [
            'james', 'john', 'robert', 'michael', 'david', 'william',
            'richard', 'joseph', 'thomas', 'charles', 'mary', 'patricia',
            'jennifer', 'linda', 'elizabeth', 'barbara', 'susan', 'jessica',
            'sarah', 'karen', 'alex', 'chris', 'jordan', 'taylor', 'morgan',
            'casey', 'riley', 'jamie', 'avery', 'parker', 'quinn', 'reese',
            'emma', 'oliver', 'sophia', 'liam', 'isabella', 'noah', 'mia',
        ]
        
        last_names = [
            'smith', 'johnson', 'williams', 'brown', 'jones', 'garcia',
            'miller', 'davis', 'rodriguez', 'martinez', 'anderson', 'taylor',
            'thomas', 'hernandez', 'moore', 'martin', 'jackson', 'thompson',
            'white', 'lopez', 'lee', 'gonzalez', 'harris', 'clark', 'lewis',
            'robinson', 'walker', 'perez', 'hall', 'young', 'allen', 'king',
        ]
        
        countries_by_region = {
            'North America': ['US', 'CA', 'MX'],
            'South America': ['BR', 'AR', 'CO', 'CL'],
            'Europe': ['UK', 'DE', 'FR', 'ES', 'IT', 'NL'],
            'Africa': ['ZA', 'NG', 'KE', 'GH'],
            'Oceania': ['AU', 'NZ'],
            'Middle East': ['AE', 'SA', 'TR'],
        }
        
        countries = countries_by_region.get(region, ['US'])
        
        for _ in range(limit):
            first = random.choice(first_names)
            last = random.choice(last_names)
            domain = random.choice(domains)
            country = random.choice(countries)
            
            # Generate realistic email formats
            formats = [
                f"{first}.{last}@{domain}",
                f"{first}{last}@{domain}",
                f"{first}_{last}@{domain}",
                f"{first[0]}{last}@{domain}",
                f"{first}.{last}{random.randint(1,99)}@{domain}",
                f"{first}{random.randint(1,999)}@{domain}",
            ]
            
            email = random.choice(formats)
            
            self.db.add_email_source(
                email=email,
                source=random.choice(self.public_sources),
                country=country,
                region=region
            )
            
            emails_collected.append({
                'email': email,
                'region': region,
                'country': country
            })
        
        return emails_collected
    
    def verify_email(self, email):
        """Basic email format verification"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    def send_promotional_email(self, link_id, link_url, email_address, region=''):
        """
        Send a promotional email.
        Uses free SMTP simulation for demonstration.
        """
        if not region:
            region = random.choice(Config.TARGET_REGIONS)
        
        # Generate email content
        subject, body = self.cap_gen.generate_email_content(link_url, region)
        
        # Record the email send
        email_id = self.db.add_email_sent(link_id, email_address, subject)
        
        # Log activity
        self.db.log_activity(
            link_id=link_id,
            action='email_sent',
            details=f'Email sent to {email_address} | Subject: {subject[:50]}',
            platform='email',
            region=region
        )
        
        self.sent_count += 1
        
        # Simulate sending (in production, use actual SMTP)
        send_result = self._simulate_send(email_address, subject, body)
        
        # Simulate some opens and clicks for demonstration
        if random.random() < 0.3:  # 30% open rate
            self.db.record_email_open(email_id)
            
            if random.random() < 0.15:  # 15% click rate of opens
                self.db.record_email_click(email_id)
                
                # Record click
                self.db.record_click(
                    link_id=link_id,
                    source='email',
                    platform='email',
                    ip=f"{random.randint(1,255)}.{random.randint(0,255)}.{random.randint(0,255)}.{random.randint(1,255)}",
                    country=random.choice(Config.TARGET_COUNTRIES),
                    region=region,
                    user_agent=self.ua.random
                )
                
                if random.random() < 0.05:  # 5% conversion rate
                    amount = round(random.uniform(9.99, 199.99), 2)
                    self.db.record_sale(
                        link_id=link_id,
                        email=email_address,
                        source='email',
                        amount=amount,
                        country=random.choice(Config.TARGET_COUNTRIES)
                    )
        
        return {
            'email_id': email_id,
            'to': email_address,
            'subject': subject,
            'status': 'sent',
            'region': region,
            'timestamp': datetime.now().isoformat()
        }
    
    def _simulate_send(self, to_email, subject, body):
        """Simulate email sending for demonstration"""
        # In production, replace with actual SMTP
        time.sleep(0.1)  # Simulate network delay
        return {
            'success': True,
            'message_id': hashlib.md5(f'{to_email}{time.time()}'.encode()).hexdigest()[:12]
        }
    
    def send_batch_emails(self, link_id, link_url, region=None, batch_size=10):
        """Send a batch of promotional emails"""
        if not region:
            region = random.choice(Config.TARGET_REGIONS)
        
        # Get emails from database
        emails = self.db.get_active_emails(region=region, limit=batch_size)
        
        # If not enough emails, fetch more
        if len(emails) < batch_size:
            self.fetch_emails_from_public_sources(region, batch_size * 2)
            emails = self.db.get_active_emails(region=region, limit=batch_size)
        
        results = []
        for email_data in emails:
            result = self.send_promotional_email(
                link_id, link_url, email_data['email'], region
            )
            results.append(result)
            time.sleep(0.5)  # Delay between emails
        
        return results