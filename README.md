# Telegram AI Bot

A professional, modular Telegram bot with AI capabilities, built with Django, React, and modern DevOps practices.

## Features

### 1. AI Chat
- Support for multiple AI providers: OpenAI, Gemini, Claude, DeepSeek, Qwen, Mistral, OpenRouter
- Easy model configuration via settings
- Telegram button-based model selection
- Conversation history storage
- Custom system prompts
- Streaming responses
- Support for text, images, audio, and PDF

### 2. Novel Writer
- AI-powered novel writing
- Chapter continuation
- Database storage
- PDF and DOCX export
- AI cover generation
- Genre categorization
- Chapter editing

### 3. Professional Downloader
- YouTube, Instagram, TikTok, Facebook, Pinterest, X (Twitter), Threads
- Image, video, and audio download
- Quality selection
- Progress tracking

### 4. Image Generation
- DALL-E, Stable Diffusion, SDXL support
- Model selection
- Image storage
- Telegram delivery

### 5. Text-to-Speech
- Multiple voices
- Multiple languages (English, Persian, Arabic, Spanish, French, German, Japanese, Korean, Turkish)

### 6. Speech-to-Text
- Whisper
- Gemini
- Multiple models

### 7. Translation
- 100+ languages
- Auto-detection

### 8. OCR
- Text extraction from images
- Persian and English support
- Table extraction

### 9. PDF Tools
- Text to PDF
- PDF text extraction
- AI summarization

### 10. User Management
- Registration, profiles, roles
- Admin, request limits
- Free and premium subscriptions

### 11. Admin Panel
- Django Admin
- User statistics
- Revenue tracking
- Logs
- AI model management

### 12. Payment
- Credit purchase system
- Monthly subscriptions
- Discount codes

## Architecture

```
telegram-ai-bot/
├── backend/           # Django backend
│   ├── config/        # Django settings
│   ├── apps/          # Django apps
│   │   ├── users/     # User management
│   │   ├── ai_chat/   # AI chat module
│   │   ├── novel/     # Novel writer
│   │   ├── downloader/# Downloader
│   │   ├── image_gen/ # Image generation
│   │   ├── tts/       # Text to speech
│   │   ├── stt/       # Speech to text
│   │   ├── translation/# Translation
│   │   ├── ocr/       # OCR
│   │   ├── pdf_tools/ # PDF tools
│   │   ├── payment/   # Payment
│   │   └── common/    # Common utilities
│   └── tests/         # Unit tests
├── bot/               # Telegram bot
│   ├── handlers/      # Command handlers
│   ├── services/      # Service classes
│   ├── keyboards/     # Bot keyboards
│   ├── middlewares/    # Bot middlewares
│   └── utils/         # Utility functions
├── frontend/          # React frontend
│   ├── src/
│   │   ├── pages/     # React pages
│   │   ├── components/# React components
│   │   ├── api/       # API client
│   │   └── store/     # Redux store
│   └── public/
├── nginx/             # Nginx configuration
├── docker-compose.yml # Docker Compose
├── Dockerfile.backend # Backend Dockerfile
├── Dockerfile.bot     # Bot Dockerfile
├── Dockerfile.frontend# Frontend Dockerfile
└── requirements.txt   # Python dependencies
```

## Tech Stack

- **Backend:** Django 5.1, Django REST Framework, PostgreSQL, Redis, Celery
- **Bot:** python-telegram-bot
- **Frontend:** React, Tailwind CSS, Redux Toolkit, Vite
- **Auth:** JWT (djangorestframework-simplejwt)
- **Storage:** S3 Compatible (boto3)
- **Deployment:** Docker, Docker Compose, Nginx, Gunicorn

## Quick Start

### Prerequisites
- Docker & Docker Compose
- Python 3.12+
- Node.js 20+
- PostgreSQL 16
- Redis 7

### 1. Clone and configure
```bash
git clone <repo-url>
cd telegram-ai-bot
cp .env.example .env
# Edit .env with your API keys
```

### 2. Start with Docker
```bash
docker-compose up -d
```

### 3. Or start manually

**Backend:**
```bash
cd backend
pip install -r ../requirements.txt
python manage.py migrate
python manage.py seed_db
python manage.py createsuperuser
python manage.py runserver
```

**Bot:**
```bash
python -m bot.main
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

### 4. Access
- API: http://localhost:8000/api/v1/
- API Docs: http://localhost:8000/api/docs/
- Admin: http://localhost:8000/admin/
- Frontend: http://localhost:3000

## Configuration

### Adding New AI Models
Edit `bot/config.py` to add new models. The models are loaded from the database on startup.

### Adding New AI Providers
1. Create a new provider class in `backend/apps/ai_chat/services.py`
2. Add the slug to `PROVIDER_MAP`
3. Add API key env var in `backend/config/settings.py`
4. Create a database migration

### Adding New Features
1. Create a new Django app in `backend/apps/`
2. Create handler in `bot/handlers/`
3. Add URL routing
4. Register in Django admin

## Testing

```bash
cd backend
pytest
```

## License

MIT License
