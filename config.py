import os

class Config:
    SECRET_KEY = os.urandom(24).hex()
    DATABASE_PATH = os.path.join(os.path.dirname(__file__), 'database', 'promospread.db')
    GENERATED_IMAGES_PATH = os.path.join(os.path.dirname(__file__), 'static', 'generated_images')
    
    # Server config
    HOST = '127.0.0.1'
    PORT = 5000
    
    # Target regions (excluding Asia)
    TARGET_REGIONS = [
        'North America', 'South America', 'Europe', 
        'Africa', 'Oceania', 'Middle East'
    ]
    
    TARGET_COUNTRIES = [
        # North America
        'United States', 'Canada', 'Mexico',
        # South America
        'Brazil', 'Argentina', 'Colombia', 'Chile', 'Peru',
        # Europe
        'United Kingdom', 'Germany', 'France', 'Spain', 'Italy',
        'Netherlands', 'Sweden', 'Norway', 'Denmark', 'Finland',
        'Poland', 'Switzerland', 'Austria', 'Belgium', 'Portugal',
        'Ireland', 'Czech Republic', 'Romania', 'Greece',
        # Africa
        'South Africa', 'Nigeria', 'Kenya', 'Ghana', 'Egypt',
        'Morocco', 'Tanzania', 'Ethiopia',
        # Oceania
        'Australia', 'New Zealand',
        # Middle East (non-Asian parts)
        'Turkey', 'UAE', 'Saudi Arabia',
    ]
    
    # Posting intervals (seconds)
    MIN_POST_INTERVAL = 60
    MAX_POST_INTERVAL = 300
    
    # Social platforms to target (free methods)
    PLATFORMS = [
        'reddit', 'pinterest', 'tumblr', 'blogger',
        'medium', 'wordpress_com', 'mix', 'folkd',
        'diigo', 'scoopit', 'instapaper', 'pocket',
        'flipboard', 'twitter_free', 'facebook_groups',
        'linkedin_posts', 'quora', 'vk', 'ok_ru',
        'telegram_channels', 'discord_servers', 'whatsapp_groups',
        'craigslist', 'classified_ads', 'forum_posts',
        'blog_comments', 'guestbook_posts'
    ]
    
    # Email settings
    EMAIL_BATCH_SIZE = 50
    EMAIL_DELAY = 5  # seconds between emails
    
    # Professional caption styles
    CAPTION_STYLES = [
        'business_professional',
        'friendly_recommendation', 
        'exclusive_offer',
        'limited_time',
        'success_story',
        'expert_review',
        'community_pick',
        'trending_now'
    ]
    
    # Image styles
    IMAGE_STYLES = [
        'modern_gradient',
        'professional_card',
        'social_banner',
        'minimalist',
        'bold_typography',
        'elegant_dark',
        'vibrant_colors',
        'corporate_clean'
    ]