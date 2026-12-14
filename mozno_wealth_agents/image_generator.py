import os
import json
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont

class ImageGenerator:
    """
    Generates visual assets using Google's Imagen 3 (Nano Banana) API,
    falling back to high-end programmatically drawn local vectors if keys are offline.
    """
    def __init__(self, secrets=None):
        self.secrets = secrets or self._load_secrets()
        self.api_key = self.secrets.get("GEMINI_API_KEY")
        self.has_key = self.api_key and self.api_key != "your_gemini_api_key_here"

    def _load_secrets(self):
        config_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'config')
        secrets_file = os.path.join(config_dir, 'secrets.json')
        secrets = {}
        if os.path.exists(secrets_file):
            try:
                with open(secrets_file, 'r', encoding='utf-8') as f:
                    secrets = json.load(f)
            except Exception:
                pass
        
        for key in ["GEMINI_API_KEY", "TAVILY_API_KEY", "APIFY_API_KEY", "OPENROUTER_API_KEY", "ELEVENLABS_API_KEY", "ELEVENLABS_VOICE_ID", "HEYGEN_API_KEY"]:
            val = os.getenv(key)
            if val and val != f"your_{key.lower()}_here":
                secrets[key] = val
        return secrets

    def generate_blog_cover(self, topic, output_path):
        """Generates a premium 16:9 cover image for the blog post."""
        prompt = f"A premium luxury finance graphic on a dark charcoal #0D0D0D base, with champagne gold #C5A059 accent lines and Midnight Navy #0A1628 card panels, financial charts using emerald #2ECC71 and coral red #E74C3C data colors, Playfair Display headings, 60-30-10 color ratio, high-resolution 16:9, topic: {topic}"
        
        if self.has_key:
            print(f"? Calling Imagen 3 (Nano Banana) to generate blog cover...")
            try:
                self._call_imagen_api(prompt, output_path, aspect_ratio="16:9")
                return
            except Exception as e:
                print(f"?? Imagen 3 cover generation failed: {e}. Falling back to programmatic draw.")
        
        # Local high-end programmatic draw fallback
        self._draw_luxury_placeholder(
            title="MOZNO WEALTH",
            subtitle=topic,
            size=(1920, 1080),
            output_path=output_path,
            gradient_type="diagonal"
        )

    def generate_carousel_slides(self, topic, slides_copy, output_dir):
        """Generates visual backgrounds for each slide of a LinkedIn Carousel."""
        os.makedirs(output_dir, exist_ok=True)
        print(f"? Generating {len(slides_copy)} slide assets for LinkedIn Carousel...")
        
        for idx, slide_text in enumerate(slides_copy):
            slide_path = os.path.join(output_dir, f"slide_{idx + 1}.png")
            prompt = f"Sleek modern minimalist finance layout on a dark canvas with glassmorphism card overlays (#0A1628 surface at 60% opacity, backdrop-filter blur), champagne gold #C5A059 geometric accent lines, 60-30-10 color ratio, Poppins typography, premium 1:1 square ratio, slide theme: {slide_text}"
            
            if self.has_key:
                try:
                    self._call_imagen_api(prompt, slide_path, aspect_ratio="1:1")
                    # Once the background is generated, draw the slide copy on top of it
                    self._overlay_text_on_image(slide_path, f"Slide {idx+1}", slide_text)
                    continue
                except Exception as e:
                    print(f"?? Slide {idx+1} generation failed: {e}. Using programmatic draw.")
            
            # Local high-end draw
            self._draw_luxury_placeholder(
                title=f"Slide {idx + 1}",
                subtitle=slide_text,
                size=(1080, 1080),
                output_path=slide_path,
                gradient_type="radial"
            )

    def generate_video_background(self, topic, output_path):
        """Generates a 9:16 visual background for the Hyperframes video editing timeline."""
        prompt = f"A premium abstract financial background with radial gradient from center #1A1A2E to edges #0D0D0D, vertical champagne gold #C5A059 kinetic accent bars, midnight navy #0A1628 surface panels, minimalist luxury aesthetic, 9:16 aspect ratio, high resolution"
        
        if self.has_key:
            print(f"? Calling Imagen 3 (Nano Banana) to generate vertical video background...")
            try:
                self._call_imagen_api(prompt, output_path, aspect_ratio="9:16")
                return
            except Exception as e:
                print(f"?? Imagen 3 video background generation failed: {e}. Using programmatic draw.")
        
        # Local 9:16 fallback
        self._draw_luxury_placeholder(
            title="MOZNO WEALTH",
            subtitle=topic,
            size=(1080, 1920),
            output_path=output_path,
            gradient_type="vertical"
        )

    def _call_imagen_api(self, prompt, output_path, aspect_ratio="1:1"):
        """Calls Google GenAI client for Image generation."""
        from google import genai
        from google.genai import types
        
        client = genai.Client(api_key=self.api_key)
        # Use standard model ID or fallback
        model_id = 'imagen-3.0-generate-002'
        
        response = client.models.generate_images(
            model=model_id,
            prompt=prompt,
            config=types.GenerateImagesConfig(
                number_of_images=1,
                aspect_ratio=aspect_ratio,
                output_mime_type="image/png"
            )
        )
        
        if response.generated_images:
            img_bytes = response.generated_images[0].image.image_bytes
            image = Image.open(BytesIO(img_bytes))
            image.save(output_path)
            print(f"? Success! Saved asset to {os.path.basename(output_path)}")
        else:
            raise ValueError("Empty image response from API")

    def _draw_luxury_placeholder(self, title, subtitle, size, output_path, gradient_type="diagonal"):
        """Draws a premium dark-and-gold gradient image locally if API keys are offline."""
        img = Image.new("RGBA", size, "#0D0D0D")
        draw = ImageDraw.Draw(img)
        w, h = size

        # Helper: draw radial center glow (#1A1A2E center fading to #0D0D0D edges)
        def _draw_radial_glow(draw, w, h, max_radius=None):
            if max_radius is None:
                max_radius = int(max(w, h) * 0.6)
            for r_circle in range(max_radius, 0, -8):
                factor = 1.0 - (r_circle / max_radius)
                # Interpolate from #0D0D0D (13,13,13) at edges to #1A1A2E (26,26,46) at center
                rg = int(13 + (26 - 13) * factor)
                gg = int(13 + (26 - 13) * factor)
                bg = int(13 + (46 - 13) * factor)
                draw.ellipse([w//2 - r_circle, h//2 - r_circle, w//2 + r_circle, h//2 + r_circle], fill=(rg, gg, bg, 255))

        # 1. Draw elegant gradients with radial center glow
        if gradient_type == "diagonal":
            for i in range(h):
                # Interpolate from #0D0D0D (13,13,13) to #0A1628 (10,22,40) — Midnight Navy
                factor = i / h
                r = int(13 + (10 - 13) * factor)
                g = int(13 + (22 - 13) * factor)
                b = int(13 + (40 - 13) * factor)
                draw.line([(0, i), (w, i)], fill=(r, g, b, 255))
            # Radial center glow overlay
            _draw_radial_glow(draw, w, h)
            # Elegant Champagne Gold borders
            draw.rectangle([10, 10, w-10, h-10], outline="#C5A059", width=3)
        elif gradient_type == "radial":
            # Radial glow from center #1A1A2E to edges #0D0D0D
            _draw_radial_glow(draw, w, h, max_radius=int(w * 1.5))
            # Overlay subtle gradient toward Midnight Navy surface
            for i in range(h):
                factor = i / h
                r = int(13 + (10 - 13) * factor)
                g = int(13 + (22 - 13) * factor)
                b = int(13 + (40 - 13) * factor)
                draw.line([(0, i), (w, i)], fill=(r, g, b, 60))
            draw.rectangle([10, 10, w-10, h-10], outline="#C5A059", width=2)
        else: # vertical
            for i in range(h):
                # Interpolate from #0D0D0D to #0A1628 — Midnight Navy
                factor = i / h
                r = int(13 + (10 - 13) * factor)
                g = int(13 + (22 - 13) * factor)
                b = int(13 + (40 - 13) * factor)
                draw.line([(0, i), (w, i)], fill=(r, g, b, 255))
            # Radial center glow overlay
            _draw_radial_glow(draw, w, h)
            # Vertical champagne gold kinetic accent bars
            draw.line([(w//2, h//4), (w//2, h*3//4)], fill="#C5A059", width=4)
            draw.rectangle([15, 15, w-15, h-15], outline="#C5A059", width=1)

        # Draw translucent glassmorphism Midnight Navy background card overlay for readability
        if gradient_type == "diagonal": # 16:9 Cover
            draw.rectangle([w//10, h//4, w - w//10, h*3//4], fill=(10, 22, 40, 200), outline="#C5A059", width=2)
        elif gradient_type == "radial": # 1:1 Carousel
            draw.rectangle([80, h//2 - 250, w - 80, h//2 + 250], fill=(10, 22, 40, 190), outline="#C5A059", width=2)
        else: # 9:16 Video Background
            draw.rectangle([60, h//4, w - 60, h*3//4], fill=(10, 22, 40, 185), outline="#C5A059", width=2)

        # 2. Add text with scalable premium fonts
        try:
            font_title = ImageFont.truetype("georgia.ttf", int(h * 0.055) if gradient_type != "radial" else 52)
            font_sub = ImageFont.truetype("arial.ttf", int(h * 0.035) if gradient_type != "radial" else 36)
        except IOError:
            font_title = ImageFont.load_default()
            font_sub = ImageFont.load_default()

        # Draw Title — Champagne Gold
        title_y = h // 3 - 30 if gradient_type == "diagonal" else (h // 2 - 170 if gradient_type == "radial" else h // 3 + 20)
        draw.text((w // 2, title_y), title, fill="#C5A059", font=font_title, anchor="mm")
        
        # Word wrap subtitle
        words = subtitle.split()
        lines = []
        current_line = []
        for word in words:
            current_line.append(word)
            if len(" ".join(current_line)) > (32 if gradient_type != "radial" else 28):
                lines.append(" ".join(current_line[:-1]))
                current_line = [word]
        lines.append(" ".join(current_line))
        
        # Highlight first word in subtitle slides (Labour Law Advisor style)
        y_offset = title_y + int(h * 0.09) if gradient_type != "radial" else h // 2 - 80
        for line in lines[:5]:
            line_words = line.split()
            if line_words:
                first_word = line_words[0]
                rest = " ".join(line_words[1:]) if len(line_words) > 1 else ""
                
                # Measure
                if hasattr(draw, 'textbbox') and not isinstance(font_sub, ImageFont.ImageFont):
                    full_line_bbox = draw.textbbox((0, 0), line, font=font_sub)
                    full_line_width = full_line_bbox[2] - full_line_bbox[0]
                    first_bbox = draw.textbbox((0, 0), first_word + " ", font=font_sub)
                    first_width = first_bbox[2] - first_bbox[0]
                else:
                    full_line_width = len(line) * (14 if font_sub != ImageFont.load_default() else 8)
                    first_width = len(first_word + " ") * (14 if font_sub != ImageFont.load_default() else 8)
                    
                x_start = w // 2 - full_line_width // 2
                draw.text((x_start, y_offset), first_word, fill="#C5A059", font=font_sub, anchor="lm")
                if rest:
                    draw.text((x_start + first_width, y_offset), rest, fill="#F5F0E8", font=font_sub, anchor="lm")
            y_offset += int(h * 0.055) if gradient_type != "radial" else 48
            
        img.convert("RGB").save(output_path, "PNG")
        print(f"? Success! Generated luxury vector asset to {os.path.basename(output_path)}")

    def _overlay_text_on_image(self, image_path, title, subtitle):
        """Helper to print text overlays cleanly on top of API generated slides."""
        img = Image.open(image_path).convert("RGBA")
        draw = ImageDraw.Draw(img)
        w, h = img.size
        
        # Load premium scalable fonts
        try:
            font_title = ImageFont.truetype("georgia.ttf", 52)
            font_sub = ImageFont.truetype("arial.ttf", 36)
        except IOError:
            font_title = ImageFont.load_default()
            font_sub = ImageFont.load_default()
            
        # Draw translucent glassmorphism plate in Midnight Navy
        draw.rectangle([80, h//2 - 250, w - 80, h//2 + 250], fill=(10, 22, 40, 190), outline="#C5A059", width=2)
        
        # Title — Champagne Gold
        draw.text((w//2, h//2 - 170), title, fill="#C5A059", font=font_title, anchor="mm")
        
        # Basic line wrap
        words = subtitle.split()
        lines = []
        current_line = []
        for word in words:
            current_line.append(word)
            if len(" ".join(current_line)) > 28:
                lines.append(" ".join(current_line[:-1]))
                current_line = [word]
        lines.append(" ".join(current_line))
        
        # Gold keyword highlighting: first word in Champagne Gold, rest in Off-White
        y_offset = h//2 - 80
        for line in lines[:5]:
            line_words = line.split()
            if line_words:
                first_word = line_words[0]
                rest = " ".join(line_words[1:]) if len(line_words) > 1 else ""
                
                # Measure first word width for positioning
                if hasattr(draw, 'textbbox') and not isinstance(font_sub, ImageFont.ImageFont):
                    full_line_bbox = draw.textbbox((0, 0), line, font=font_sub)
                    full_line_width = full_line_bbox[2] - full_line_bbox[0]
                    first_bbox = draw.textbbox((0, 0), first_word + " ", font=font_sub)
                    first_width = first_bbox[2] - first_bbox[0]
                else:
                    full_line_width = len(line) * (14 if font_sub != ImageFont.load_default() else 8)
                    first_width = len(first_word + " ") * (14 if font_sub != ImageFont.load_default() else 8)
                    
                x_start = w//2 - full_line_width//2
                draw.text((x_start, y_offset), first_word, fill="#C5A059", font=font_sub, anchor="lm")
                if rest:
                    draw.text((x_start + first_width, y_offset), rest, fill="#F5F0E8", font=font_sub, anchor="lm")
            y_offset += 48
            
        img.convert("RGB").save(image_path, "PNG")

if __name__ == "__main__":
    ig = ImageGenerator()
    ig.generate_blog_cover("SEBI Capital Guidelines", "test_cover.png")
