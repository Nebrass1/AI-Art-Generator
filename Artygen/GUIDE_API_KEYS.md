# 🔐 Guide de Configuration des Clés API - Artygen

## 📋 Étapes à suivre :

### 1. 🤖 Obtenir une Clé API Google Gemini

1. Va sur : https://makersuite.google.com/app/apikey
2. Connecte-toi avec ton compte Google
3. Clique sur "Create API Key"
4. Copie ta nouvelle clé API

### 2. 🤗 Obtenir un Token Hugging Face

1. Va sur : https://huggingface.co/settings/tokens
2. Crée un compte ou connecte-toi
3. Clique sur "New Token"
4. Choisis "Write" comme type de token
5. Copie ton nouveau token

### 3. 📝 Mettre à jour le fichier .env

Ouvre le fichier `.env` et remplace :

```bash
# Remplace cette ligne :
GEMINI_API_KEY=VOTRE_CLE_GEMINI_ICI

# Par ta vraie clé :
GEMINI_API_KEY=ta_vraie_cle_gemini_ici

# Remplace cette ligne :
HF_TOKEN=VOTRE_TOKEN_HUGGINGFACE_ICI

# Par ton vrai token :
HF_TOKEN=hf_ton_vrai_token_ici
```

### 4. 🔒 Sécurité Importante !

- ❌ **NE JAMAIS** commiter le fichier `.env` avec de vraies clés
- ✅ Le fichier `.env` est déjà dans `.gitignore`
- ✅ Utilise `.env.example` comme modèle pour les autres développeurs

### 5. 🧪 Tester la Configuration

Après avoir mis tes clés, redémarre le serveur Django :

```bash
# Dans le terminal avec l'environnement virtuel activé :
python manage.py runserver
```

### 🆘 En cas de problème :

- Vérifie que tes clés n'ont pas d'espaces avant/après
- Assure-toi que les tokens sont valides et actifs
- Redémarre le serveur après chaque modification

### 💡 Fonctionnalités qui utilisent ces clés :

- **Gemini API** : Génération de bios utilisateur, descriptions d'événements, suggestions
- **Hugging Face** : Génération d'images d'art avec IA