from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.files.base import ContentFile
import requests
import base64
from PIL import Image
import io
import os
from dotenv import load_dotenv
from artwork.models import Artwork
from category.models import Category


# Charger les variables d'environnement
load_dotenv()

# Importer les secrets depuis le fichier local
try:
    from secrets import HUGGINGFACE_TOKEN
except ImportError:
    HUGGINGFACE_TOKEN = os.getenv("HF_TOKEN", "")

# Configuration API
# FLUX.1-schnell : Modèle rapide et de haute qualité pour la génération d'images
API_URL = "https://router.huggingface.co/hf-inference/models/black-forest-labs/FLUX.1-schnell"
HF_TOKEN = HUGGINGFACE_TOKEN

def query_huggingface(payload):
    """Try HuggingFace API first"""
    headers = {"Authorization": f"Bearer {HF_TOKEN}"}
    
    try:
        response = requests.post(API_URL, headers=headers, json=payload, timeout=60)
        print("HuggingFace Status Code:", response.status_code)
        
        if response.status_code == 200:
            return response.content
        elif response.status_code == 402:
            # Credit limit reached
            raise Exception("HuggingFace credits exhausted")
        elif response.status_code == 503:
            raise Exception("Model loading")
        else:
            raise Exception(f"HuggingFace error: {response.status_code}")
            
    except Exception as e:
        print(f"HuggingFace failed: {e}")
        raise

def query_pollinations(prompt):
    """Fallback to free Pollinations.ai service"""
    try:
        import urllib.parse
        
        # Pollinations.ai - Free AI image generation
        base_url = "https://image.pollinations.ai/prompt/"
        encoded_prompt = urllib.parse.quote(prompt)
        params = "?width=800&height=800&model=flux&enhance=true"
        full_url = f"{base_url}{encoded_prompt}{params}"
        
        print(f"Trying Pollinations.ai: {full_url[:100]}...")
        response = requests.get(full_url, timeout=60)
        
        if response.status_code == 200 and len(response.content) > 1000:
            print(f"✅ Pollinations.ai success: {len(response.content)} bytes")
            return response.content
        else:
            raise Exception(f"Pollinations error: {response.status_code}")
            
    except Exception as e:
        print(f"Pollinations.ai failed: {e}")
        raise

def query(payload):
    """Generate image with fallback system: HuggingFace -> Pollinations.ai"""
    prompt = payload.get("inputs", "")
    
    # Try HuggingFace first
    try:
        return query_huggingface(payload)
    except Exception as hf_error:
        print(f"HuggingFace failed: {hf_error}")
        
        # Try Pollinations.ai as fallback
        try:
            return query_pollinations(prompt)
        except Exception as pol_error:
            print(f"Pollinations.ai failed: {pol_error}")
            
            # If all services fail
            raise Exception("🚫 All AI image services are temporarily unavailable. Please try again later.")

def generate_image(request):
    if request.method == 'POST':
        prompt = request.POST.get('prompt')
        style = request.POST.get('style')  # Get the selected style from the form
        if prompt and style:
            try:
                # Combiner le prompt avec le style pour une meilleure génération
                full_prompt = f"{prompt}, {style} style, high quality, detailed"
                
                # Send the prompt to the API
                image_bytes = query({"inputs": full_prompt})
                
                # Open the image
                image = Image.open(io.BytesIO(image_bytes))
                
                # Convert the image to a format that can be rendered in the template
                img_io = io.BytesIO()
                image.save(img_io, 'PNG')
                img_io.seek(0)
                image_data = base64.b64encode(img_io.read()).decode('utf-8')

                # Render the result template with the image
                categories = Category.objects.all()
                return render(request, 'result.html', {
                    'prompt': prompt,
                    'style': style,
                    'image_data': image_data,
                    'categories': categories,
                })
            except Exception as e:
                return render(request, 'generate_image.html', {
                    'error': str(e),
                })
            

    return render(request, 'generate_image.html')

@login_required
def save_generated_artwork(request):
    """Save the generated artwork to the database"""
    if request.method == 'POST':
        try:
            # Get form data
            image_data = request.POST.get('image_data')
            prompt = request.POST.get('prompt')
            style = request.POST.get('style', '')
            category_id = request.POST.get('category_id')
            
            if not image_data or not prompt:
                messages.error(request, "Missing data to save the artwork.")
                return redirect('generate_image')
            
            # Decode base64 image
            image_bytes = base64.b64decode(image_data)
            
            # Create a unique filename
            import uuid
            filename = f"ai_generated_{uuid.uuid4()}.png"
            
            # Get or create a default category for AI-generated artworks
            if category_id:
                category = Category.objects.get(id=category_id)
            else:
                category, created = Category.objects.get_or_create(
                    name="AI Generated",
                    defaults={'description': "Artworks generated by artificial intelligence"}
                )
            
            # Create the artwork
            artwork = Artwork(
                title=f"AI: {prompt[:50]}",  # Limit title to 50 characters
                description=f"Generated by AI with prompt: {prompt}\nStyle: {style}",
                category=category,
                user=request.user,
                tags=f"ai-generated,{style},{prompt}"
            )
            
            # Save the image file
            artwork.file.save(filename, ContentFile(image_bytes), save=True)
            
            messages.success(request, "🎨 Artwork saved successfully!")
            return redirect('artwork_list')
            
        except Exception as e:
            messages.error(request, f"Error during saving: {str(e)}")
            return redirect('generate_image')
    
    return redirect('generate_image')
