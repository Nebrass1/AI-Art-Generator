#!/usr/bin/env python
"""
Test script pour vérifier la configuration Hugging Face
"""
import os
import requests
from dotenv import load_dotenv

# Charger les variables d'environnement
load_dotenv()

def test_huggingface_api():
    """Test de l'API Hugging Face avec la nouvelle URL"""
    
    # Récupérer le token depuis .env
    hf_token = os.getenv('HF_TOKEN')
    
    if not hf_token:
        print("❌ HF_TOKEN non trouvé dans le fichier .env")
        return False
        
    print(f"✅ Token trouvé: {hf_token[:10]}...")
    
    # Nouvelle URL de l'API
    api_url = "https://router.huggingface.co/hf-inference/models/black-forest-labs/FLUX.1-schnell"
    
    headers = {
        "Authorization": f"Bearer {hf_token}",
        "Content-Type": "application/json"
    }
    
    # Test payload simple
    payload = {
        "inputs": "A beautiful sunset over mountains",
        "parameters": {
            "num_inference_steps": 4,
            "guidance_scale": 0.0
        }
    }
    
    try:
        print("🔄 Test de l'API Hugging Face...")
        response = requests.post(api_url, headers=headers, json=payload, timeout=30)
        
        if response.status_code == 200:
            print("✅ API Hugging Face fonctionne correctement!")
            return True
        else:
            print(f"❌ Erreur API: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Erreur lors du test: {str(e)}")
        return False

if __name__ == "__main__":
    test_huggingface_api()