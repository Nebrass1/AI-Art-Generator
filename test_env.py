#!/usr/bin/env python
"""Test script pour vérifier l'environnement"""

try:
    import django
    print(f"✅ Django version: {django.get_version()}")
except ImportError:
    print("❌ Django n'est pas installé")

try:
    import widget_tweaks
    print("✅ widget_tweaks est installé")
except ImportError:
    print("❌ widget_tweaks n'est pas installé")

try:
    import pandas
    print("✅ pandas est installé")
except ImportError:
    print("❌ pandas n'est pas installé")

try:
    import google.generativeai
    print("✅ google-generativeai est installé")
except ImportError:
    print("❌ google-generativeai n'est pas installé")

import sys
print(f"Python executable: {sys.executable}")
print(f"Python version: {sys.version}")