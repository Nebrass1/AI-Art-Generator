"""
Multi-Modal Event Generator
Combines text (Gemini AI) and image (HuggingFace) generation for events
"""

import os
import requests
import base64
from PIL import Image
import io
from django.core.files.base import ContentFile
import google.generativeai as genai
from django.conf import settings
from dotenv import load_dotenv

load_dotenv()


class MultiModalEventGenerator:
    """
    Generates both event description (text) and event image from a single prompt
    Input: Text prompt
    Output: Text description + Generated image
    """

    def __init__(self):
        # Configure Gemini API for text generation
        self.gemini_api_key = getattr(settings, 'GEMINI_API_KEY', None)
        if not self.gemini_api_key:
            raise ValueError("GEMINI_API_KEY not configured for multi-modal generation")

        genai.configure(api_key=self.gemini_api_key)
        self.text_model = genai.GenerativeModel('gemini-flash-latest')

        # Configure HuggingFace API for image generation
        try:
            from secrets import HUGGINGFACE_TOKEN
            self.hf_token = HUGGINGFACE_TOKEN
        except ImportError:
            self.hf_token = os.getenv("HF_TOKEN", "")

        if not self.hf_token:
            raise ValueError("HF_TOKEN not configured for image generation")

        # Use free Stable Diffusion model - reliable and accessible
        self.image_api_url = "https://api-inference.huggingface.co/models/runwayml/stable-diffusion-v1-5"

    def generate_event_description(self, title, event_type, location, date, capacity, creator_name='', tone='professional'):
        """
        Generate event description using Gemini AI
        """
        try:
            # Build prompt based on tone
            if tone == 'professional':
                prompt = f"""Create a professional event description in English for:
                
Event Title: {title}
Type: {event_type}
Location: {location}
Date: {date}
Capacity: {capacity} people
Organizer: {creator_name}

Write a compelling, professional description that:
- Highlights the event's unique value
- Includes practical details
- Encourages participation
- Uses engaging but professional language
- Is 150-250 words

The description should inspire people to attend this {event_type} event."""

            elif tone == 'creative':
                prompt = f"""Create an artistic and creative event description in English for:
                
Event Title: {title}
Type: {event_type}
Location: {location}
Date: {date}
Capacity: {capacity} people
Organizer: {creator_name}

Write a creative, artistic description that:
- Uses poetic and inspiring language
- Emphasizes the artistic vision
- Creates emotional connection
- Uses metaphors and creative expressions
- Is 150-250 words

Make it feel like an invitation to a magical artistic experience."""

            else:  # casual tone
                prompt = f"""Create a friendly, casual event description in English for:
                
Event Title: {title}
Type: {event_type}
Location: {location}
Date: {date}
Capacity: {capacity} people
Organizer: {creator_name}

Write a friendly, approachable description that:
- Uses conversational language
- Makes people feel welcome
- Emphasizes the fun and community aspect
- Is easy to read and understand
- Is 150-250 words

Make it sound like a friend inviting you to something cool."""

            # Generate description
            response = self.text_model.generate_content(prompt)
            description_text = response.text.strip()

            return {
                'success': True,
                'description': description_text,
                'error': None
            }

        except Exception as e:
            return {
                'success': False,
                'description': None,
                'error': f"Text generation error: {str(e)}"
            }

    def generate_event_image(self, title, event_type, location, description_preview=''):
        """
        Generate event image using HuggingFace Stable Diffusion with fallback models
        """
        # Try different HuggingFace endpoints and models
        models_to_try = [
            # Try direct model API (sometimes works without credits)
            "https://api-inference.huggingface.co/models/stabilityai/stable-diffusion-2-1-base",
            "https://api-inference.huggingface.co/models/runwayml/stable-diffusion-v1-5",
            "https://api-inference.huggingface.co/models/CompVis/stable-diffusion-v1-4"
        ]
        
        # Try HuggingFace first, then try alternative free services, then placeholder
        try:
            # Use the new router endpoint
            router_url = "https://router.huggingface.co/hf-inference/models/runwayml/stable-diffusion-v1-5"
            result = self._try_generate_with_model(router_url, title, event_type, location, description_preview)
            if result['success']:
                return result
        except Exception as e:
            # Log that HuggingFace failed
            pass
        
        # Try alternative free AI service
        try:
            result = self._try_alternative_ai_generation(title, event_type, location)
            if result['success']:
                return result
        except Exception as e:
            pass
            
        # If all AI services fail, generate a placeholder image
        return self._generate_placeholder_image(title, event_type, location)
        
    def _try_generate_with_model(self, model_url, title, event_type, location, description_preview=''):
        """
        Try to generate image with a specific model
        """
        try:
            # Create artistic prompt for image generation (simplified for better compatibility)
            image_prompt = f"""Beautiful artistic poster for {event_type} event, modern design, vibrant colors, abstract art elements, gallery aesthetic, professional composition, artistic lighting, no text"""

            # Make request to HuggingFace API
            headers = {"Authorization": f"Bearer {self.hf_token}"}
            payload = {
                "inputs": image_prompt,
                "parameters": {
                    "guidance_scale": 7.5,
                    "num_inference_steps": 20
                }
            }

            response = requests.post(
                model_url, 
                headers=headers, 
                json=payload, 
                timeout=60
            )

            if response.status_code == 503:
                # Model is loading - this is expected with free tier, raise to try next model
                raise Exception(f"Model loading (503)")

            if response.status_code == 401:
                raise Exception(f"Invalid API token (401)")

            if response.status_code == 402:
                error_msg = "HuggingFace credit limit reached"
                try:
                    error_detail = response.json().get('error', '')
                    if 'exceeded' in error_detail.lower() and 'credits' in error_detail.lower():
                        error_msg = "HuggingFace monthly credits exceeded - using local generation"
                except:
                    pass
                raise Exception(error_msg)

            if response.status_code != 200:
                error_detail = ""
                try:
                    error_detail = response.json().get('error', 'Unknown error')
                except:
                    error_detail = response.text[:100] if response.text else 'No error details'
                
                raise Exception(f"API error {response.status_code}: {error_detail}")

            # Process the image
            image_bytes = response.content
            image = Image.open(io.BytesIO(image_bytes))

            # Convert to RGB if necessary
            if image.mode != 'RGB':
                image = image.convert('RGB')

            # Save to bytes
            img_buffer = io.BytesIO()
            image.save(img_buffer, format='PNG', quality=95)
            img_buffer.seek(0)

            # Create Django file
            filename = f"generated_event_{title[:30]}.png"
            image_file = ContentFile(img_buffer.read(), name=filename)

            return {
                'success': True,
                'image_file': image_file,
                'error': None
            }

        except Exception as e:
            # Re-raise to let the calling method try next model
            raise e

    def generate_multimodal_event(self, title, event_type, location, date, capacity, creator_name='', tone='professional'):
        """
        Generate both description and image for an event
        
        Returns:
            dict: {
                'text_success': bool,
                'image_success': bool,
                'description': str,
                'image_file': ContentFile,
                'text_error': str,
                'image_error': str,
                'overall_success': bool
            }
        """
        # Generate text description
        text_result = self.generate_event_description(
            title, event_type, location, date, capacity, creator_name, tone
        )

        # Generate image (with preview of description for context)
        description_preview = text_result.get('description', '')[:200] if text_result['success'] else ''
        image_result = self.generate_event_image(title, event_type, location, description_preview)

        # Return combined results
        return {
            'text_success': text_result['success'],
            'image_success': image_result['success'],
            'description': text_result.get('description'),
            'image_file': image_result.get('image_file'),
            'text_error': text_result.get('error'),
            'image_error': image_result.get('error'),
            'overall_success': text_result['success'] and image_result['success']
        }

    def _try_alternative_ai_generation(self, title, event_type, location):
        """
        Try alternative free AI image generation services
        Using Pollinations.ai - completely free, no registration needed
        """
        try:
            # Pollinations.ai - Free AI image generation
            base_url = "https://image.pollinations.ai/prompt/"
            
            # Create a simple but effective prompt
            prompt = f"artistic event poster for {event_type}, modern design, vibrant colors, professional, gallery aesthetic"
            
            # URL encode the prompt
            import urllib.parse
            encoded_prompt = urllib.parse.quote(prompt)
            
            # Add parameters for better quality
            params = "?width=800&height=600&model=flux&enhance=true"
            full_url = f"{base_url}{encoded_prompt}{params}"
            
            # Make request (no API key needed!)
            response = requests.get(full_url, timeout=60)
            
            if response.status_code == 200 and len(response.content) > 1000:  # Valid image
                # Process the image
                image_bytes = response.content
                image = Image.open(io.BytesIO(image_bytes))
                
                # Convert to RGB if necessary
                if image.mode != 'RGB':
                    image = image.convert('RGB')
                
                # Save to bytes
                img_buffer = io.BytesIO()
                image.save(img_buffer, format='PNG', quality=95)
                img_buffer.seek(0)
                
                # Create Django file
                filename = f"ai_generated_event_{title[:20].replace(' ', '_')}.png"
                image_file = ContentFile(img_buffer.read(), name=filename)
                
                return {
                    'success': True,
                    'image_file': image_file,
                    'error': None
                }
            else:
                raise Exception(f"Alternative AI service returned status {response.status_code}")
                
        except Exception as e:
            return {
                'success': False,
                'image_file': None,
                'error': f"Alternative AI generation failed: {str(e)}"
            }

    def _generate_placeholder_image(self, title, event_type, location):
        """
        Generate a placeholder image when AI generation is unavailable
        Creates a simple text-based poster using PIL
        """
        try:
            from PIL import ImageDraw, ImageFont
            import textwrap
            
            # Create image canvas
            width, height = 800, 600
            
            # Create gradient background
            img = Image.new('RGB', (width, height))
            draw = ImageDraw.Draw(img)
            
            # Create a gradient background (simple version)
            for y in range(height):
                color_value = int(255 * (1 - y / height * 0.3))  # Subtle gradient
                color = (max(50, color_value - 100), max(80, color_value - 50), min(255, color_value + 50))
                draw.line([(0, y), (width, y)], fill=color)
            
            # Try to use a better font, fallback to default
            try:
                # Try common Windows fonts
                font_large = ImageFont.truetype("arial.ttf", 48)
                font_medium = ImageFont.truetype("arial.ttf", 32)
                font_small = ImageFont.truetype("arial.ttf", 24)
            except:
                try:
                    font_large = ImageFont.truetype("Arial", 48)
                    font_medium = ImageFont.truetype("Arial", 32) 
                    font_small = ImageFont.truetype("Arial", 24)
                except:
                    # Fallback to default font
                    font_large = ImageFont.load_default()
                    font_medium = ImageFont.load_default()
                    font_small = ImageFont.load_default()
            
            # Text colors
            text_color = (255, 255, 255)  # White
            accent_color = (255, 215, 0)  # Gold
            
            # Draw title
            title_lines = textwrap.wrap(title, width=20)
            y_pos = 80
            for line in title_lines:
                bbox = draw.textbbox((0, 0), line, font=font_large)
                text_width = bbox[2] - bbox[0]
                x_pos = (width - text_width) // 2
                draw.text((x_pos, y_pos), line, fill=accent_color, font=font_large)
                y_pos += 60
            
            # Draw event type
            y_pos += 40
            bbox = draw.textbbox((0, 0), event_type, font=font_medium)
            text_width = bbox[2] - bbox[0]
            x_pos = (width - text_width) // 2
            draw.text((x_pos, y_pos), event_type, fill=text_color, font=font_medium)
            
            # Draw location
            y_pos += 60
            location_text = f"📍 {location}"
            bbox = draw.textbbox((0, 0), location_text, font=font_small)
            text_width = bbox[2] - bbox[0]
            x_pos = (width - text_width) // 2
            draw.text((x_pos, y_pos), location_text, fill=text_color, font=font_small)
            
            # Draw decorative elements
            # Simple border
            draw.rectangle([(20, 20), (width-20, height-20)], outline=accent_color, width=3)
            
            # Art-themed decoration (simple geometric shapes)
            for i in range(5):
                x = 50 + i * 140
                y = height - 80
                draw.ellipse([x, y, x+30, y+30], outline=accent_color, width=2)
            
            # Save to bytes
            img_buffer = io.BytesIO()
            img.save(img_buffer, format='PNG', quality=95)
            img_buffer.seek(0)
            
            # Create Django file
            filename = f"placeholder_event_{title[:20].replace(' ', '_')}.png"
            image_file = ContentFile(img_buffer.read(), name=filename)
            
            return {
                'success': True,
                'image_file': image_file,
                'error': None
            }
            
        except Exception as e:
            return {
                'success': False,
                'image_file': None,
                'error': f"Could not generate placeholder image: {str(e)}"
            }


# Singleton instance
_multimodal_generator_instance = None

def get_multimodal_event_generator():
    """Return a singleton instance of the multi-modal event generator"""
    global _multimodal_generator_instance
    if _multimodal_generator_instance is None:
        _multimodal_generator_instance = MultiModalEventGenerator()
    return _multimodal_generator_instance