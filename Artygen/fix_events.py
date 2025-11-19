#!/usr/bin/env python
"""
Script pour nettoyer les événements avec des images problématiques
"""
import os
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'artify.settings')
django.setup()

from events.models import Event

def fix_events_with_bad_images():
    """Supprimer ou corriger les événements avec des images invalides"""
    print("🔍 Vérification des événements...")
    
    events = Event.objects.all()
    print(f"📊 Total des événements: {events.count()}")
    
    problematic_events = []
    
    for event in events:
        try:
            # Tenter d'accéder à l'URL de l'image si elle existe
            if event.image:
                _ = event.image.url
                print(f"✅ {event.title}: Image OK")
            else:
                print(f"⚠️ {event.title}: Pas d'image (OK)")
        except ValueError as e:
            print(f"❌ {event.title}: Problème d'image - {str(e)}")
            problematic_events.append(event)
    
    if problematic_events:
        print(f"\n🛠️ Trouvé {len(problematic_events)} événements problématiques:")
        for event in problematic_events:
            print(f"  - {event.title} (ID: {event.id})")
        
        choice = input("\n❓ Voulez-vous supprimer ces événements? (y/n): ")
        if choice.lower() == 'y':
            for event in problematic_events:
                print(f"🗑️ Suppression de: {event.title}")
                event.delete()
            print("✅ Événements problématiques supprimés!")
        else:
            print("ℹ️ Aucune suppression effectuée")
    else:
        print("✅ Tous les événements sont OK!")

if __name__ == "__main__":
    fix_events_with_bad_images()