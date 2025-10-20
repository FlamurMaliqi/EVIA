# EVIA - AI Voice Assistant

<div align="center">
  <img src="https://img.shields.io/badge/React-18-blue?style=for-the-badge&logo=react" />
  <img src="https://img.shields.io/badge/TypeScript-5.0-blue?style=for-the-badge&logo=typescript" />
  <img src="https://img.shields.io/badge/FastAPI-0.100-green?style=for-the-badge&logo=fastapi" />
  <img src="https://img.shields.io/badge/PostgreSQL-15-blue?style=for-the-badge&logo=postgresql" />
  <img src="https://img.shields.io/badge/Redis-7-red?style=for-the-badge&logo=redis" />
  <img src="https://img.shields.io/badge/Docker-24-blue?style=for-the-badge&logo=docker" />
</div>

## 🎯 Overview

EVIA is a modern, full-stack AI voice assistant application that provides real-time voice transcription, intelligent responses, and seamless user management. Built with cutting-edge technologies, it offers a complete solution for voice-based interactions with AI.

### ✨ Key Features

- **🎤 Real-time Voice Transcription** - Live speech-to-text using Deepgram
- **🤖 AI-Powered Responses** - Intelligent conversations using Groq's Llama models
- **👥 User Management** - Complete authentication and user administration
- **📝 Prompt Management** - Configurable AI system prompts
- **🌐 WebSocket Communication** - Real-time bidirectional communication
- **📱 Responsive Design** - Modern, mobile-friendly interface
- **🔐 Secure Authentication** - JWT-based authentication with role-based access
- **📊 Admin Dashboard** - Comprehensive administration interface

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Backend       │    │   Database      │
│   (React/TS)    │◄──►│   (FastAPI)     │◄──►│   (PostgreSQL)  │
│   Port: 8080    │    │   Port: 8000    │    │   Port: 5432    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │              ┌─────────────────┐              │
         └──────────────►│     Redis       │◄─────────────┘
                        │   (Cache)       │
                        │   Port: 6379    │
                        └─────────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose
- Node.js 18+ (for local development)
- Python 3.8+ (for local development)

### Option 1: Docker (Recommended)

```bash
# Clone the repository
git clone <repository-url>
cd EVIA

# Start all services
docker-compose up --build

# Access the application
# Frontend: http://localhost:8080
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### Option 2: Local Development

```bash
# 1. Start PostgreSQL and Redis
docker-compose up postgres redis -d

# 2. Backend setup
cd EVIA-backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
alembic upgrade head
python run_server.py

# 3. Frontend setup
cd EVIA-frontend
npm install
npm run dev
```

## 📁 Project Structure

```
EVIA/
├── EVIA-frontend/          # React TypeScript frontend
│   ├── src/
│   │   ├── components/     # Reusable UI components
│   │   ├── pages/          # Page components
│   │   ├── services/       # API services
│   │   ├── hooks/          # Custom React hooks
│   │   └── contexts/       # React contexts
│   ├── Dockerfile
│   └── README.md
├── EVIA-backend/           # FastAPI backend
│   ├── backend/
│   │   ├── api/            # API routes and models
│   │   ├── core/           # Core configuration
│   │   └── db/             # Database models and migrations
│   ├── Dockerfile
│   └── README.md
├── docker-compose.yml      # Full stack orchestration
├── setup-local.sh          # Local development setup script
└── README.md               # This file
```

## 🛠️ Technology Stack

### Frontend
- **React 18** - Modern UI library
- **TypeScript** - Type-safe JavaScript
- **Vite** - Fast build tool
- **Tailwind CSS** - Utility-first CSS framework
- **Shadcn/ui** - Beautiful component library
- **React Router** - Client-side routing
- **Axios** - HTTP client

### Backend
- **FastAPI** - Modern Python web framework
- **SQLModel** - Type-safe ORM
- **Alembic** - Database migrations
- **Pydantic** - Data validation
- **JWT** - Authentication
- **WebSockets** - Real-time communication
- **Redis** - Caching and sessions

### Database & Infrastructure
- **PostgreSQL** - Primary database
- **Redis** - Caching and session storage
- **Docker** - Containerization
- **Docker Compose** - Multi-container orchestration

### AI & Voice
- **Deepgram** - Speech-to-text transcription
- **Groq** - AI language model inference
- **WebRTC** - Real-time audio streaming

## 🔧 Configuration

### Environment Variables

Create `.env` files in each directory:

**Backend (.env)**
```env
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/evia_local
REDIS_URL=redis://localhost:6379/
SECRET_KEY=your-secret-key-here
DEEPGRAM_API_KEY=your-deepgram-api-key
GROQ_API_KEY=your-groq-api-key
```

**Frontend (.env)**
```env
VITE_BACKEND_URL=http://localhost:8000
VITE_WS_URL=ws://localhost:8000
```

## 📚 API Documentation

Once running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Key Endpoints

- `POST /login/` - User authentication
- `GET /users/me/` - Get current user
- `GET /chat/` - List user chats
- `POST /chat/` - Create new chat
- `GET /prompts/` - Get system prompts
- `WebSocket /ws/transcribe/{chat_id}` - Real-time transcription

## 🎨 Features Showcase

### Voice Transcription
- Real-time speech-to-text conversion
- Support for multiple languages
- Live transcript display with interim results
- Audio quality optimization

### AI Conversations
- Context-aware responses
- Configurable system prompts
- Multi-turn conversations
- Suggestion generation

### User Management
- Secure authentication
- Role-based access control
- User profile management
- Admin dashboard

## 🚀 Deployment

### Production Deployment

```bash
# Build production images
docker-compose -f docker-compose.prod.yml build

# Deploy to production
docker-compose -f docker-compose.prod.yml up -d
```

### Environment-Specific Configurations

- **Development**: `docker-compose.yml`
- **Production**: `docker-compose.prod.yml`
- **Testing**: `docker-compose.test.yml`

## 🧪 Testing

```bash
# Backend tests
cd EVIA-backend
pytest

# Frontend tests
cd EVIA-frontend
npm test

# Integration tests
docker-compose -f docker-compose.test.yml up --abort-on-container-exit
```

## 📈 Performance

- **Frontend**: Optimized with Vite, code splitting, and lazy loading
- **Backend**: Async/await patterns, connection pooling, Redis caching
- **Database**: Indexed queries, efficient migrations
- **Real-time**: WebSocket connections with heartbeat monitoring

## 🔒 Security

- JWT-based authentication
- Password hashing with bcrypt
- CORS configuration
- Input validation and sanitization
- SQL injection prevention
- XSS protection

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👨‍💻 Author

**Your Name**
- GitHub: [@yourusername](https://github.com/yourusername)
- LinkedIn: [Your LinkedIn](https://linkedin.com/in/yourprofile)
- Portfolio: [Your Portfolio](https://yourportfolio.com)

## 🙏 Acknowledgments

- Deepgram for speech-to-text capabilities
- Groq for AI inference
- The open-source community for amazing tools and libraries

---

<div align="center">
  <p>Built with ❤️ using modern web technologies</p>
  <p>⭐ Star this repository if you found it helpful!</p>
</div>