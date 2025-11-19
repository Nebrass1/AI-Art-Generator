#!/usr/bin/env python
"""
Script pour découvrir les modèles Gemini disponibles
"""
import os
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'artify.settings')
django.setup()

import google.generativeai as genai
from django.conf import settings

def discover_available_models():
    """Découvrir les modèles Gemini disponibles"""
    
    # Configurer l'API
    api_key = settings.GEMINI_API_KEY
    if not api_key:
        print("❌ GEMINI_API_KEY non configurée")
        return
    
    genai.configure(api_key=api_key)
    
    try:
        print("🔍 Découverte des modèles Gemini disponibles...")
        models = genai.list_models()
        
        print("📋 Modèles trouvés:")
        working_models = []
        
        for model in models:
            print(f"   - {model.name}")
            if 'generateContent' in model.supported_generation_methods:
                working_models.append(model.name.split('/')[-1])
                print(f"     ✅ Supporte generateContent")
            else:
                print(f"     ❌ Ne supporte pas generateContent")
        
        print(f"\n🎯 Modèles utilisables pour generateContent: {len(working_models)}")
        for model in working_models:
            print(f"   - {model}")
        
        # Test du premier modèle disponible
        if working_models:
            test_model = working_models[0]
            print(f"\n🧪 Test du modèle: {test_model}")
            try:
                model = genai.GenerativeModel(test_model)
                response = model.generate_content("Hello, write a short sentence about art.")
                print(f"✅ Test réussi: {response.text[:50]}...")
            except Exception as e:
                print(f"❌ Erreur lors du test: {str(e)[:100]}...")
    
    except Exception as e:
        print(f"❌ Erreur lors de la découverte: {str(e)}")

if __name__ == "__main__":
    discover_available_models()