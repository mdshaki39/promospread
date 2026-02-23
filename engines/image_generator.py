from PIL import Image, ImageDraw, ImageFont
import random
import os
import hashlib
from config import Config

class ImageGenerator:
    def __init__(self):
        os.makedirs(Config.GENERATED_IMAGES_PATH, exist_ok=True)
        self.width = 1200
        self.height = 630  # Standard OG image size
        
        self.color_palettes = [
            # Modern gradients
            {'bg1': '#667eea', 'bg2': '#764ba2', 'text': '#ffffff', 'accent': '#f093fb'},
            {'bg1': '#f093fb', 'bg2': '#f5576c', 'text': '#ffffff', 'accent': '#ffd700'},
            {'bg1': '#4facfe', 'bg2': '#00f2fe', 'text': '#ffffff', 'accent': '#1a1a2e'},
            {'bg1': '#43e97b', 'bg2': '#38f9d7', 'text': '#1a1a2e', 'accent': '#ffffff'},
            {'bg1': '#fa709a', 'bg2': '#fee140', 'text': '#1a1a2e', 'accent': '#ffffff'},
            {'bg1': '#a18cd1', 'bg2': '#fbc2eb', 'text': '#1a1a2e', 'accent': '#ffffff'},
            {'bg1': '#fad0c4', 'bg2': '#ffd1ff', 'text': '#1a1a2e', 'accent': '#667eea'},
            {'bg1': '#ff9a9e', 'bg2': '#fecfef', 'text': '#1a1a2e', 'accent': '#ffffff'},
            {'bg1': '#1a1a2e', 'bg2': '#16213e', 'text': '#ffffff', 'accent': '#e94560'},
            {'bg1': '#0f3460', 'bg2': '#16213e', 'text': '#ffffff', 'accent': '#e94560'},
            {'bg1': '#2d3436', 'bg2': '#636e72', 'text': '#ffffff', 'accent': '#00b894'},
            {'bg1': '#6c5ce7', 'bg2': '#a29bfe', 'text': '#ffffff', 'accent': '#ffeaa7'},
        ]
    
    def hex_to_rgb(self, hex_color):
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
    
    def create_gradient(self, draw, width, height, color1, color2, direction='diagonal'):
        c1 = self.hex_to_rgb(color1)
        c2 = self.hex_to_rgb(color2)
        
        for y in range(height):
            for x in range(width):
                if direction == 'diagonal':
                    ratio = (x + y) / (width + height)
                elif direction == 'horizontal':
                    ratio = x / width
                else:
                    ratio = y / height
                
                r = int(c1[0] + (c2[0] - c1[0]) * ratio)
                g = int(c1[1] + (c2[1] - c1[1]) * ratio)
                b = int(c1[2] + (c2[2] - c1[2]) * ratio)
                draw.point((x, y), fill=(r, g, b))
    
    def create_gradient_fast(self, img, color1, color2):
        """Fast gradient using numpy-free method"""
        c1 = self.hex_to_rgb(color1)
        c2 = self.hex_to_rgb(color2)
        
        width, height = img.size
        
        for y in range(height):
            ratio = y / height
            r = int(c1[0] + (c2[0] - c1[0]) * ratio)
            g = int(c1[1] + (c2[1] - c1[1]) * ratio)
            b = int(c1[2] + (c2[2] - c1[2]) * ratio)
            
            draw = ImageDraw.Draw(img)
            draw.line([(0, y), (width, y)], fill=(r, g, b))
        
        return img
    
    def get_font(self, size=40):
        """Try to get a good font, fallback to default"""
        font_paths = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
            "C:/Windows/Fonts/arial.ttf",
            "C:/Windows/Fonts/calibrib.ttf",
            "C:/Windows/Fonts/segoeui.ttf",
            "/System/Library/Fonts/Helvetica.ttc",
            "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
        ]
        
        for path in font_paths:
            if os.path.exists(path):
                try:
                    return ImageFont.truetype(path, size)
                except:
                    continue
        
        try:
            return ImageFont.truetype("arial.ttf", size)
        except:
            return ImageFont.load_default()
    
    def wrap_text(self, text, font, max_width, draw):
        """Wrap text to fit within max_width"""
        words = text.split()
        lines = []
        current_line = ""
        
        for word in words:
            test_line = f"{current_line} {word}".strip()
            bbox = draw.textbbox((0, 0), test_line, font=font)
            width = bbox[2] - bbox[0]
            
            if width <= max_width:
                current_line = test_line
            else:
                if current_line:
                    lines.append(current_line)
                current_line = word
        
        if current_line:
            lines.append(current_line)
        
        return lines
    
    def add_decorative_elements(self, draw, width, height, accent_color):
        """Add professional decorative elements"""
        accent_rgb = self.hex_to_rgb(accent_color)
        
        style = random.choice(['circles', 'lines', 'dots', 'corner', 'border'])
        
        if style == 'circles':
            for _ in range(5):
                x = random.randint(0, width)
                y = random.randint(0, height)
                r = random.randint(20, 80)
                draw.ellipse(
                    [x-r, y-r, x+r, y+r], 
                    outline=(*accent_rgb, 60), 
                    width=2
                )
        
        elif style == 'lines':
            for i in range(3):
                y = random.randint(50, height - 50)
                draw.line(
                    [(50, y), (width - 50, y)], 
                    fill=(*accent_rgb, 30), 
                    width=1
                )
        
        elif style == 'dots':
            for _ in range(30):
                x = random.randint(0, width)
                y = random.randint(0, height)
                r = random.randint(2, 6)
                draw.ellipse(
                    [x-r, y-r, x+r, y+r], 
                    fill=(*accent_rgb, 40)
                )
        
        elif style == 'corner':
            # Top-left corner decoration
            draw.rectangle([0, 0, 8, 100], fill=(*accent_rgb, 180))
            draw.rectangle([0, 0, 100, 8], fill=(*accent_rgb, 180))
            # Bottom-right corner decoration
            draw.rectangle([width-8, height-100, width, height], fill=(*accent_rgb, 180))
            draw.rectangle([width-100, height-8, width, height], fill=(*accent_rgb, 180))
        
        elif style == 'border':
            draw.rectangle([10, 10, width-10, height-10], outline=(*accent_rgb, 80), width=2)
    
    def generate_image(self, title, subtitle='', link_url='', style=None):
        """Generate a professional promotional image"""
        if style is None:
            style = random.choice(Config.IMAGE_STYLES)
        
        palette = random.choice(self.color_palettes)
        
        # Create RGBA image for transparency support
        img = Image.new('RGBA', (self.width, self.height), (0, 0, 0, 255))
        
        # Apply gradient background
        img = self.create_gradient_fast(img, palette['bg1'], palette['bg2'])
        
        draw = ImageDraw.Draw(img)
        
        # Add decorative elements
        self.add_decorative_elements(draw, self.width, self.height, palette['accent'])
        
        # Title
        title_font = self.get_font(52)
        title_color = self.hex_to_rgb(palette['text'])
        
        title_lines = self.wrap_text(title, title_font, self.width - 160, draw)
        
        # Calculate vertical positioning
        total_text_height = len(title_lines) * 65
        if subtitle:
            total_text_height += 80
        
        start_y = (self.height - total_text_height) // 2 - 30
        
        for i, line in enumerate(title_lines[:3]):  # Max 3 lines
            bbox = draw.textbbox((0, 0), line, font=title_font)
            text_width = bbox[2] - bbox[0]
            x = (self.width - text_width) // 2
            y = start_y + i * 65
            
            # Shadow
            draw.text((x+2, y+2), line, fill=(0, 0, 0, 100), font=title_font)
            # Main text
            draw.text((x, y), line, fill=title_color, font=title_font)
        
        # Subtitle
        if subtitle:
            sub_font = self.get_font(28)
            sub_lines = self.wrap_text(subtitle, sub_font, self.width - 200, draw)
            sub_y = start_y + len(title_lines[:3]) * 65 + 30
            
            for i, line in enumerate(sub_lines[:2]):  # Max 2 lines
                bbox = draw.textbbox((0, 0), line, font=sub_font)
                text_width = bbox[2] - bbox[0]
                x = (self.width - text_width) // 2
                
                accent_rgb = self.hex_to_rgb(palette['accent'])
                draw.text((x, sub_y + i * 40), line, fill=accent_rgb, font=sub_font)
        
        # CTA Button
        cta_texts = [
            "Learn More →", "Get Started →", "Discover Now →",
            "Check It Out →", "See Details →", "Explore →",
            "Find Out More →", "Get Yours →", "Start Now →"
        ]
        cta_text = random.choice(cta_texts)
        cta_font = self.get_font(24)
        
        bbox = draw.textbbox((0, 0), cta_text, font=cta_font)
        cta_width = bbox[2] - bbox[0] + 60
        cta_height = 50
        cta_x = (self.width - cta_width) // 2
        cta_y = self.height - 100
        
        accent_rgb = self.hex_to_rgb(palette['accent'])
        draw.rounded_rectangle(
            [cta_x, cta_y, cta_x + cta_width, cta_y + cta_height],
            radius=25,
            fill=accent_rgb
        )
        
        # CTA text
        bbox = draw.textbbox((0, 0), cta_text, font=cta_font)
        text_width = bbox[2] - bbox[0]
        text_x = cta_x + (cta_width - text_width) // 2
        text_y = cta_y + 12
        
        # Determine CTA text color based on accent brightness
        brightness = sum(accent_rgb) / 3
        cta_text_color = (0, 0, 0) if brightness > 128 else (255, 255, 255)
        draw.text((text_x, text_y), cta_text, fill=cta_text_color, font=cta_font)
        
        # Watermark / branding
        small_font = self.get_font(14)
        draw.text(
            (self.width - 200, self.height - 30), 
            "★ Verified Offer", 
            fill=(*title_color, 120), 
            font=small_font
        )
        
        # Convert to RGB for saving as JPEG
        img_rgb = Image.new('RGB', img.size, (255, 255, 255))
        img_rgb.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
        
        # Save
        filename = f"promo_{hashlib.md5(f'{title}{random.random()}'.encode()).hexdigest()[:12]}.jpg"
        filepath = os.path.join(Config.GENERATED_IMAGES_PATH, filename)
        img_rgb.save(filepath, 'JPEG', quality=90)
        
        return filepath, filename
    
    def generate_email_banner(self, title, subtitle=''):
        """Generate a smaller banner for emails"""
        orig_w, orig_h = self.width, self.height
        self.width = 600
        self.height = 300
        
        filepath, filename = self.generate_image(title, subtitle)
        
        self.width = orig_w
        self.height = orig_h
        
        return filepath, filename