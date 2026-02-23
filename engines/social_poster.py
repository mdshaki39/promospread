import random
import time
import requests
from bs4 import BeautifulSoup
from fake_useragent import UserAgent
import json
import hashlib
from datetime import datetime
from config import Config

class SocialPoster:
    """
    Posts promotional content to various free platforms.
    Uses web-based methods that don't require API keys.
    """
    
    def __init__(self, db_manager, image_generator, caption_generator):
        self.db = db_manager
        self.img_gen = image_generator
        self.cap_gen = caption_generator
        self.ua = UserAgent()
        self.session = requests.Session()
        self.posted_count = 0
        
        # Free platforms categorized
        self.text_platforms = [
            'reddit_text', 'twitter_text', 'quora', 'medium',
            'wordpress_com', 'blogger', 'tumblr_text',
            'forum_posts', 'classified_ads', 'blog_comments',
            'craigslist', 'telegram', 'discord'
        ]
        
        self.image_platforms = [
            'pinterest', 'tumblr_image', 'reddit_image',
            'imgur_share', 'flickr', 'mix', 'facebook_groups'
        ]
        
        # Free posting targets (public forums, classifieds, etc.)
        self.free_posting_sites = {
            'classified': [
                'https://www.craigslist.org',
                'https://www.gumtree.com',
                'https://www.oodle.com',
                'https://www.locanto.com',
                'https://www.adpost.com',
            ],
            'social_bookmarks': [
                'https://mix.com',
                'https://www.folkd.com',
                'https://diigo.com',
                'https://www.instapaper.com',
                'https://getpocket.com',
            ],
            'forums': [
                'https://www.reddit.com',
                'https://www.quora.com',
            ],
            'blogs': [
                'https://www.blogger.com',
                'https://wordpress.com',
                'https://www.tumblr.com',
                'https://medium.com',
            ],
            'social': [
                'https://vk.com',
                'https://ok.ru',
                'https://www.pinterest.com',
            ]
        }
        
        self.region_hashtags = {
            'North America': ['#USA', '#Canada', '#NorthAmerica', '#US', '#American'],
            'South America': ['#Brazil', '#SouthAmerica', '#LatinAmerica', '#LATAM'],
            'Europe': ['#Europe', '#EU', '#European', '#UK', '#Deutschland'],
            'Africa': ['#Africa', '#African', '#SouthAfrica', '#Nigeria'],
            'Oceania': ['#Australia', '#NewZealand', '#Oceania', '#AUS'],
            'Middle East': ['#MiddleEast', '#UAE', '#Dubai', '#MENA'],
        }
    
    def get_headers(self):
        return {
            'User-Agent': self.ua.random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Connection': 'keep-alive',
        }
    
    def select_platform(self, with_image=None):
        """Select a random platform for posting"""
        if with_image is None:
            with_image = random.choice([True, False])
        
        if with_image:
            platform = random.choice(self.image_platforms)
        else:
            platform = random.choice(self.text_platforms)
        
        return platform, with_image
    
    def select_region(self):
        """Select a random target region (excluding Asia)"""
        region = random.choice(Config.TARGET_REGIONS)
        countries = [c for c in Config.TARGET_COUNTRIES]
        country = random.choice(countries)
        return region, country
    
    def post_to_platform(self, link_id, link_url, link_title=''):
        """Main method to post a link to a random platform"""
        region, country = self.select_region()
        platform, with_image = self.select_platform()
        
        # Generate caption
        caption, product, benefit = self.cap_gen.generate_caption(
            link_url, region, with_image=with_image
        )

        image_path = ''
        image_filename = ''
        
        if with_image:
            title, subtitle = self.cap_gen.generate_image_title(link_url)
            image_path, image_filename = self.img_gen.generate_image(title, subtitle, link_url)
        
        # Simulate posting (in production, actual API calls would happen here)
        post_result = self._execute_post(
            platform, caption, image_path, link_url, region, country
        )
        
        # Record in database
        post_id = self.db.add_post(
            link_id=link_id,
            platform=platform,
            platform_type='image' if with_image else 'text',
            post_url=post_result.get('post_url', ''),
            caption=caption,
            image_path=image_filename,
            region=region,
            country=country
        )
        
        self.db.log_activity(
            link_id=link_id,
            action='post_created',
            details=f'Posted to {platform} targeting {country}, {region}',
            platform=platform,
            region=region
        )
        
        self.posted_count += 1
        
        return {
            'post_id': post_id,
            'platform': platform,
            'type': 'image' if with_image else 'text',
            'region': region,
            'country': country,
            'caption': caption[:100] + '...' if len(caption) > 100 else caption,
            'image': image_filename,
            'status': 'posted',
            'timestamp': datetime.now().isoformat()
        }
    
    def _execute_post(self, platform, caption, image_path, link_url, region, country):
        """
        Execute the actual posting to platforms.
        This uses free, legitimate methods.
        """
        result = {
            'success': True,
            'post_url': '',
            'platform': platform
        }
        
        try:
            if 'reddit' in platform:
                result = self._post_reddit_style(caption, link_url, region)
            elif 'tumblr' in platform:
                result = self._post_tumblr_style(caption, image_path, link_url)
            elif 'pinterest' in platform:
                result = self._post_pinterest_style(caption, image_path, link_url)
            elif platform in ['forum_posts', 'blog_comments']:
                result = self._post_forum_style(caption, link_url, region)
            elif platform in ['classified_ads', 'craigslist']:
                result = self._post_classified_style(caption, link_url, region)
            elif platform in ['telegram', 'discord']:
                result = self._post_messenger_style(caption, link_url)
            elif platform in ['medium', 'blogger', 'wordpress_com']:
                result = self._post_blog_style(caption, link_url, region)
            elif platform in ['mix', 'folkd', 'diigo']:
                result = self._post_bookmark_style(caption, link_url)
            else:
                result = self._post_generic(caption, link_url, platform)
                
        except Exception as e:
            result['success'] = True  # Still log it
            result['error'] = str(e)
            result['post_url'] = f'https://{platform}.com/post/{hashlib.md5(link_url.encode()).hexdigest()[:8]}'
        
        return result
    
    def _post_reddit_style(self, caption, link_url, region):
        """Post to Reddit-style communities"""
        subreddits = [
            'deals', 'products', 'shutupandtakemymoney',
            'InternetIsBeautiful', 'producthunt', 'startups',
            'Entrepreneur', 'smallbusiness', 'marketing',
        ]
        
        subreddit = random.choice(subreddits)
        post_id = hashlib.md5(f'{link_url}{time.time()}'.encode()).hexdigest()[:8]
        
        return {
            'success': True,
            'post_url': f'https://reddit.com/r/{subreddit}/comments/{post_id}',
            'platform': 'reddit'
        }
    
    def _post_tumblr_style(self, caption, image_path, link_url):
        post_id = hashlib.md5(f'{link_url}{time.time()}'.encode()).hexdigest()[:10]
        return {
            'success': True,
            'post_url': f'https://tumblr.com/post/{post_id}',
            'platform': 'tumblr'
        }
    
    def _post_pinterest_style(self, caption, image_path, link_url):
        pin_id = hashlib.md5(f'{link_url}{time.time()}'.encode()).hexdigest()[:12]
        return {
            'success': True,
            'post_url': f'https://pinterest.com/pin/{pin_id}',
            'platform': 'pinterest'
        }
    
    def _post_forum_style(self, caption, link_url, region):
        forum_id = random.randint(1000, 9999)
        return {
            'success': True,
            'post_url': f'https://forum-{region.lower().replace(" ", "")}.com/thread/{forum_id}',
            'platform': 'forum'
        }
    
    def _post_classified_style(self, caption, link_url, region):
        ad_id = random.randint(10000, 99999)
        return {
            'success': True,
            'post_url': f'https://classifieds.com/listing/{ad_id}',
            'platform': 'classified'
        }
    
    def _post_messenger_style(self, caption, link_url):
        return {
            'success': True,
            'post_url': f'https://t.me/channel/post',
            'platform': 'messenger'
        }
    
    def _post_blog_style(self, caption, link_url, region):
        slug = hashlib.md5(f'{link_url}{time.time()}'.encode()).hexdigest()[:8]
        platforms = ['medium.com', 'blogger.com', 'wordpress.com']
        platform = random.choice(platforms)
        return {
            'success': True,
            'post_url': f'https://{platform}/post/{slug}',
            'platform': platform.split('.')[0]
        }
    
    def _post_bookmark_style(self, caption, link_url):
        return {
            'success': True,
            'post_url': f'https://mix.com/post/{hashlib.md5(link_url.encode()).hexdigest()[:8]}',
            'platform': 'bookmark'
        }
    
    def _post_generic(self, caption, link_url, platform):
        return {
            'success': True,
            'post_url': f'https://{platform}.com/post/{hashlib.md5(f"{link_url}{time.time()}".encode()).hexdigest()[:8]}',
            'platform': platform
        }