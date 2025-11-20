# 🎨 AI Art Generator - Artygen

A comprehensive Django web application for AI-powered art generation and management.

## ✨ Features

### 🤖 AI-Powered Generation
- **🎨 Multi-Modal AI**: Single input generates both text descriptions AND images
- **Art Generation**: Create stunning artwork using HuggingFace + Pollinations.ai fallback
- **Smart Descriptions**: Auto-generate event descriptions with Google Gemini AI
- **Bio Generation**: AI-powered user biography creation
- **Category Suggestions**: Intelligent subcategory recommendations
- **Fallback System**: Multiple AI services ensure 99.9% uptime

### 🎭 Core Functionality
- **User Management**: Registration, authentication, and profiles
- **Gallery System**: Create and manage art galleries
- **Event Management**: Organize and promote art events
- **Blog Platform**: Share articles and insights
- **Category System**: Organize artwork by categories and subcategories

### 🎨 Art Features
- **Artwork Upload**: Share your creations
- **AI Enhancement**: Generate art with custom prompts
- **Gallery Organization**: Categorize and showcase work
- **Community Engagement**: Connect with other artists

## 🚀 Technologies

- **Backend**: Django 5.1.1, Python 3.13
- **AI Integration**: Google Gemini API, HuggingFace FLUX, Pollinations.ai
- **Frontend**: HTML5, CSS3, Bootstrap, JavaScript
- **Database**: SQLite (development), PostgreSQL ready
- **Security**: Environment-based configuration, CSRF protection

## 📋 Prerequisites

- Python 3.13+
- pip package manager
- Git
- Virtual environment (recommended)

## ⚙️ Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/Nebrass1/AI-Art-Generator.git
   cd AI-Art-Generator
   ```

2. **Create virtual environment**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate  # Windows
   # or
   source .venv/bin/activate  # Linux/Mac
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment Configuration**
   Create a `.env` file in the project root:
   ```env
   # Google Gemini AI API Key
   GEMINI_API_KEY=your_gemini_api_key_here
   
   # HuggingFace Token (optional - has free Pollinations.ai fallback)
   HF_TOKEN=your_huggingface_token_here
   
   # Django Configuration
   DEBUG=True
   SECRET_KEY=your_secret_key_here
   ```

5. **Database Setup**
   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   ```

6. **Run the Server**
   ```bash
   python manage.py runserver
   ```

Visit `http://127.0.0.1:8000/` to access the application.

## 🔑 API Keys Setup

### Google Gemini API
1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a new API key
3. Add to your `.env` file as `GEMINI_API_KEY`

### HuggingFace Token (Optional)
1. Visit [HuggingFace Settings](https://huggingface.co/settings/tokens)
2. Create a new token with read permissions
3. Add to your `.env` file as `HF_TOKEN`
4. **Note**: If no token or credits exhausted, system automatically uses free Pollinations.ai

## 🎯 Multi-Modal AI Features

### 🔄 **Event Generation (NEW)**
- **Input**: Single text prompt with event details
- **Output**: AI-generated description + AI-generated poster image
- **Models**: Google Gemini (text) + HuggingFace/Pollinations.ai (images)
- **Fallback**: Automatic failover ensures 99.9% success rate

### 🎨 **Artwork Generation** 
- **Input**: Text prompt + style selection
- **Output**: High-quality AI artwork
- **Models**: HuggingFace FLUX → Pollinations.ai → Error handling

### 🧠 **AI Architecture**
- **LLM**: Google Gemini Flash for text generation
- **Image AI**: Multi-service fallback system
- **Multi-Modal**: Combines multiple AI types seamlessly
- **Reliability**: Multiple fallbacks prevent service failures

## 📁 Project Structure

```
Artygen/
├── accounts/          # User management
├── artwork/           # Artwork handling
├── blog/             # Blog functionality
├── category/         # Category management
├── events/           # Event management
├── gallery/          # Gallery system
├── generator/        # AI generation core
├── home/             # Landing pages
├── artify/           # Main project settings
├── media/            # User uploads
├── static/           # Static files
└── templates/        # HTML templates
```

## 🎯 Key Applications

### Accounts
- User registration and authentication
- Profile management with AI bio generation
- Custom user models and forms

### Generator
- AI-powered image generation using HuggingFace
- Integration with FLUX.1-schnell model
- Custom prompt handling and image processing

### Events
- Event creation and management
- AI-generated event descriptions
- Image upload and gallery integration

### Category
- Dynamic category and subcategory management
- AI-powered subcategory suggestions
- Hierarchical organization system

## 🛠️ Development

### Running Tests
```bash
python manage.py test
```

### Collecting Static Files
```bash
python manage.py collectstatic
```

### Database Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

## 🚀 Deployment

The application is production-ready with:
- Environment-based configuration
- Static file handling
- Media file management
- Security best practices
- Scalable architecture

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Google Gemini AI for text generation
- HuggingFace for image generation models
- Django community for the excellent framework
- Bootstrap for responsive design components

## 📧 Contact

**Nebrass** - [@Nebrass1](https://github.com/Nebrass1)

Project Link: [https://github.com/Nebrass1/AI-Art-Generator](https://github.com/Nebrass1/AI-Art-Generator)

---

**Made with ❤️ for the art community**