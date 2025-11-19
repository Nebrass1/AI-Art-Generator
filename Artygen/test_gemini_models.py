#!/usr/bin/env python
"""
Script pour tester les modèles Gemini et afficher les informations sur les quotas
"""
import os
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'artify.settings')
django.setup()

import google.generativeai as genai
from django.conf import settings

def test_gemini_models():
    """Tester différents modèles Gemini"""
    
    # Configurer l'API
    api_key = settings.GEMINI_API_KEY
    if not api_key:
        print("❌ GEMINI_API_KEY non configurée")
        return
    
    print(f"🔑 Utilisation de la clé: {api_key[:20]}...")
    genai.configure(api_key=api_key)
    
    models_to_test = [
        'gemini-1.5-flash',
        'gemini-1.5-pro',
        'gemini-pro'
    ]
    
    for model_name in models_to_test:
        try:
            print(f"\n🧪 Test du modèle: {model_name}")
            model = genai.GenerativeModel(model_name)
            
            # Test simple
            response = model.generate_content("Write a short description about art in 10 words maximum.")
            print(f"✅ {model_name}: {response.text[:50]}...")
            
        except Exception as e:
            print(f"❌ {model_name}: Erreur - {str(e)[:100]}...")
    
    # Afficher les informations sur les quotas
    print("\n📊 INFORMATIONS SUR LES QUOTAS GEMINI:")
    print("🔗 Gemini 1.5 Flash (Recommandé):")
    print("   - 15 requêtes par minute (gratuit)")
    print("   - 1 million de tokens par minute")
    print("   - Plus stable que les versions expérimentales")
    
    print("\n⚠️ Gemini 2.0 Flash Exp (Problématique):")
    print("   - Limites très strictes")
    print("   - Souvent en quota dépassé") 
    print("   - À éviter en production")
    
    print("\n💡 Conseils:")
    print("   - Utilise toujours gemini-1.5-flash")
    print("   - Évite les modèles 'exp' (expérimentaux)")
    print("   - Surveille ton usage sur: https://ai.google.dev/usage")

if __name__ == "__main__":
    test_gemini_models()