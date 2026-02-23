import random
from config import Config

class CaptionGenerator:
    def __init__(self):
        self.templates = {
            'business_professional': [
                "We're excited to share {product} — a solution that's been making a real difference for professionals across {region}. If you've been looking to {benefit}, this might be exactly what you need.\n\n{link}\n\n#Professional #Productivity #Innovation",
                "Introducing a smarter way to {benefit}. Thousands of professionals in {region} are already seeing results with {product}.\n\nLearn more: {link}\n\n#Business #Growth #Success",
                "Looking for a better approach to {benefit}? {product} has helped professionals across {region} achieve their goals.\n\nDiscover how: {link}\n\n#CareerGrowth #Professional",
                "Industry professionals in {region} are choosing {product} to stay ahead. Here's why it's becoming the preferred choice for {benefit}.\n\nDetails: {link}",
            ],
            'friendly_recommendation': [
                "Hey everyone! 👋 Just came across {product} and thought I'd share. If you're interested in {benefit}, you'll want to check this out!\n\n{link}\n\nLet me know what you think! 😊",
                "Found something amazing today! {product} is genuinely helpful for anyone looking to {benefit}. Honestly impressed by the quality.\n\n{link}\n\n#Recommended #MustSee",
                "Quick share for my friends in {region} — {product} is worth looking into if {benefit} matters to you. Super easy to get started!\n\n{link}",
                "Just discovered {product} and I'm genuinely impressed. Perfect for anyone in {region} who wants to {benefit}. Take a look!\n\n{link} ✨",
            ],
            'exclusive_offer': [
                "🎉 Exclusive Offer for {region}! {product} is now available with special benefits. Don't miss your chance to {benefit}.\n\n👉 {link}\n\nLimited availability!",
                "Special announcement for our {region} community! {product} now comes with exclusive perks. If you've been wanting to {benefit}, now's the time.\n\n{link}\n\n#Exclusive #LimitedOffer",
                "🌟 Just for you — {product} is offering something special to the {region} community. A great opportunity to {benefit}.\n\n{link}",
            ],
            'limited_time': [
                "⏰ Don't wait too long! {product} is available now for anyone in {region} looking to {benefit}. Interest is growing fast.\n\n{link}\n\n#ActNow",
                "Time-sensitive opportunity: {product} — the solution for {benefit} — is getting a lot of attention in {region}. See what the buzz is about.\n\n{link}",
                "📢 Heads up, {region}! {product} is trending right now. If {benefit} is important to you, check it out before everyone else does.\n\n{link}",
            ],
            'success_story': [
                "Real results speak louder than words. Users across {region} are achieving {benefit} with {product}. See their stories.\n\n{link}\n\n#SuccessStory #Results",
                "\"I never thought {benefit} could be this simple.\" — That's what users in {region} are saying about {product}.\n\nSee for yourself: {link}",
                "From {region} to the world — {product} is helping real people {benefit}. Join the community and start your journey.\n\n{link}\n\n#RealResults",
            ],
            'expert_review': [
                "After thorough evaluation, {product} stands out as a top choice for {benefit}. Particularly relevant for those in {region}.\n\nFull details: {link}\n\n#ExpertPick #Review",
                "Our analysis shows {product} delivers exceptional value for {benefit}. Highly recommended for the {region} market.\n\nLearn more: {link}\n\n#TopRated",
                "Comprehensive review: Why {product} is the go-to solution for {benefit} in {region}. Data-driven insights inside.\n\n{link}\n\n#DetailedReview",
            ],
            'community_pick': [
                "🏆 Community Favorite: {product} has been voted a top pick for {benefit} by users across {region}!\n\n{link}\n\n#CommunityChoice #TopPick",
                "The {region} community has spoken — {product} is the preferred choice for anyone wanting to {benefit}.\n\n{link}\n\n#CommunityApproved",
                "Trending in {region}: {product} is gaining momentum as the community's top recommendation for {benefit}.\n\n{link}",
            ],
            'trending_now': [
                "🔥 Trending Now in {region}: {product} — the breakthrough solution for {benefit}. See why everyone's talking about it.\n\n{link}\n\n#Trending #HotNow",
                "What's everyone in {region} looking at today? {product} — and for good reason. The solution for {benefit} that's going viral.\n\n{link}\n\n#Viral #MustSee",
                "📈 Rapidly gaining popularity: {product} for {benefit}. Users in {region} are joining by the hundreds.\n\n{link}",
            ]
        }
        
        self.benefits = [
            "boost your productivity",
            "save time and money",
            "achieve better results",
            "streamline your workflow",
            "unlock new opportunities",
            "enhance your daily routine",
            "get ahead of the competition",
            "transform your approach",
            "maximize your potential",
            "improve your efficiency",
            "reach your goals faster",
            "level up your game",
            "simplify your life",
            "make smarter decisions",
            "access premium resources",
            "discover new possibilities",
            "optimize your strategy",
            "accelerate your growth",
        ]
        
        self.products = [
            "this incredible tool",
            "this innovative solution",
            "this game-changing platform",
            "this breakthrough product",
            "this highly-rated service",
            "this must-have resource",
            "this professional tool",
            "this premium solution",
            "this top-rated platform",
            "this revolutionary system",
        ]
        
        self.email_subjects = [
            "You're Invited: Exclusive Access to {product}",
            "Don't Miss This: {benefit} Made Simple",
            "{region} Professionals Are Choosing This...",
            "Quick Question About {benefit}",
            "Your Personalized Recommendation Inside",
            "This Changed Everything for {region} Users",
            "Have You Seen This? {product} Is Trending",
            "Invitation: Join Thousands Who {benefit}",
            "Special Opportunity for {region} — Inside",
            "The Smart Way to {benefit} — See How",
            "What Everyone in {region} Is Talking About",
            "Your Next Step to {benefit}",
            "Recommended for You: {product}",
            "A Better Way to {benefit} — Discover Now",
            "Exclusive: {product} Now Available in {region}",
        ]
        
        self.email_bodies = [
            """
Hello,

I hope this message finds you well. I wanted to personally reach out because I believe you'd be interested in {product}.

Many professionals in {region} have found tremendous value in using this to {benefit}. The results speak for themselves.

If you have a moment, I'd encourage you to take a look:
{link}

The feedback from the community has been overwhelmingly positive, and I think you'll see why once you explore what's available.

Wishing you continued success,
The Team
            """,
            """
Hi there,

Quick note — if you've been looking for a way to {benefit}, you'll want to see this.

{product} has been gaining significant traction among professionals in {region}, and for good reason. It delivers real, measurable results.

See what it's all about: {link}

Feel free to reach out if you have any questions. We're here to help.

Best regards,
The Team
            """,
            """
Dear Professional,

We noticed you might be interested in solutions for {benefit}. That's why we're reaching out to share {product} with you.

Here's what makes it special:
• Trusted by professionals across {region}
• Proven results in {benefit}
• Easy to get started
• Comprehensive support available

Learn more here: {link}

Join the growing community of professionals who are already seeing results.

Warm regards,
The Team
            """,
            """
Hello,

I have an exciting update to share with you today.

{product} is now available for professionals in {region} who are serious about {benefit}. Whether you're just getting started or looking to optimize your current approach, this could be exactly what you need.

Take a closer look: {link}

Thousands have already taken the first step. Will you join them?

Best,
The Team
            """,
        ]
        
        self.text_only_posts = [
            "📢 Attention {region} professionals! Looking to {benefit}? Check out {link} — it's been getting amazing reviews from the community. Worth your time!",
            "If you're in {region} and want to {benefit}, this is for you → {link} | Trusted by thousands, simple to use, real results. 🌟",
            "Hey {region}! Found a great resource for {benefit}. Seriously impressed: {link}",
            "🔗 For anyone in {region} interested in {benefit}: {link} — You'll thank me later!",
            "{benefit}? There's a better way. Professionals in {region} are already on it: {link}",
            "Worth sharing with my {region} network: {link} — A solid solution for anyone looking to {benefit}. Check it out! ✅",
            "The #1 resource for {benefit} that {region} professionals are talking about: {link}",
            "Just sharing this gem with the {region} community → {link} | Perfect for {benefit} 💎",
        ]
    
    def generate_caption(self, link_url, region='', style=None, with_image=True):
        """Generate a professional caption"""
        if style is None:
            style = random.choice(list(self.templates.keys()))
        
        if not region:
            region = random.choice(Config.TARGET_REGIONS)
        
        product = random.choice(self.products)
        benefit = random.choice(self.benefits)
        
        if with_image:
            templates = self.templates.get(style, self.templates['friendly_recommendation'])
            template = random.choice(templates)
        else:
            template = random.choice(self.text_only_posts)
        
        caption = template.format(
            product=product,
            benefit=benefit,
            region=region,
            link=link_url
        )
        
        return caption, product, benefit
    
    def generate_email_content(self, link_url, region=''):
        """Generate professional email subject and body"""
        if not region:
            region = random.choice(Config.TARGET_REGIONS)
        
        product = random.choice(self.products)
        benefit = random.choice(self.benefits)
        
        subject = random.choice(self.email_subjects).format(
            product=product,
            benefit=benefit,
            region=region
        )
        
        body = random.choice(self.email_bodies).format(
            product=product,
            benefit=benefit,
            region=region,
            link=link_url
        ).strip()
        
        return subject, body
    
    def generate_image_title(self, link_url=''):
        """Generate a compelling title for the image"""
        titles = [
            "Discover the Smart Way to Succeed",
            "Your Next Big Opportunity Awaits",
            "Transform Your Results Today",
            "The Future of Productivity Is Here",
            "Unlock Your Full Potential",
            "Join Thousands of Satisfied Users",
            "The #1 Choice for Professionals",
            "Start Your Success Story Today",
            "Elevate Your Game — See How",
            "The Solution You've Been Looking For",
            "Expert-Recommended & Community-Approved",
            "Don't Just Dream It — Achieve It",
            "Your Path to Better Results",
            "The Breakthrough Everyone's Talking About",
            "Simple. Effective. Proven.",
        ]
        
        subtitles = [
            "Trusted by professionals worldwide",
            "Join the community of achievers",
            "See why everyone's talking about it",
            "Real results, real people",
            "Start your journey today",
            "Limited time — act now",
            "Free to explore — no commitment",
            "Discover what makes it different",
        ]
        
        return random.choice(titles), random.choice(subtitles)