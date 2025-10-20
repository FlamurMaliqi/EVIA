# EVIA Backend

<div align="center">
  <img src="https://img.shields.io/badge/FastAPI-0.100-green?style=for-the-badge&logo=fastapi" />
  <img src="https://img.shields.io/badge/Python-3.8+-blue?style=for-the-badge&logo=python" />
  <img src="https://img.shields.io/badge/PostgreSQL-15-blue?style=for-the-badge&logo=postgresql" />
  <img src="https://img.shields.io/badge/Redis-7-red?style=for-the-badge&logo=redis" />
  <img src="https://img.shields.io/badge/SQLModel-0.0.27-green?style=for-the-badge" />
</div>

## 🎯 Overview

The EVIA Backend is a high-performance FastAPI application that powers the AI voice assistant. It provides RESTful APIs, WebSocket connections for real-time communication, and integrates with various AI services for voice transcription and language processing.

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   FastAPI       │    │   PostgreSQL    │    │     Redis       │
│   Application   │◄──►│   Database      │    │     Cache       │
│                 │    │                 │    │                 │
│  ┌───────────┐  │    │  ┌───────────┐  │    │  ┌───────────┐  │
│  │   Auth    │  │    │  │   Users   │  │    │  │ Sessions  │  │
│  │   APIs    │  │    │  │   Chats   │  │    │  │   Cache   │  │
│  └───────────┘  │    │  │ Prompts   │  │    │  └───────────┘  │
│  ┌───────────┐  │    │  └───────────┘  │    └─────────────────┘
│  │WebSockets │  │    └─────────────────┘
│  │Transcribe │  │
│  └───────────┘  │
└─────────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- PostgreSQL 12+
- Redis 6+

### Local Development

```bash
# 1. Clone and navigate to backend
cd EVIA-backend

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set up environment variables
cp .env.example .env
# Edit .env with your configuration

# 5. Run database migrations
alembic upgrade head

# 6. Start the server
python run_server.py
```

### Docker

```bash
# Build and run with Docker
docker build -t evia-backend .
docker run -p 8000:8000 evia-backend
```

## 📁 Project Structure

```
EVIA-backend/
├── backend/
│   ├── api/
│   │   ├── routes/           # API route handlers
│   │   │   ├── authentication.py
│   │   │   ├── websocket.py
│   │   │   └── prompts.py
│   │   ├── models.py         # SQLModel data models
│   │   ├── dependencies.py   # FastAPI dependencies
│   │   ├── settings.py       # Configuration settings
│   │   └── main.py          # FastAPI application
│   ├── core/                 # Core configuration
│   ├── db/                   # Database utilities
│   ├── migrations/           # Alembic migrations
│   ├── requirements.txt      # Python dependencies
│   ├── run_server.py        # Server startup script
│   └── Dockerfile           # Docker configuration
├── .env.example             # Environment variables template
└── README.md               # This file
```

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the backend directory:

```env
# Database Configuration
DATABASE_URL=postgresql+asyncpg://username:password@localhost:5432/evia_db
DB_NAME=evia_db
DB_USER=username
DB_PASSWORD=password
DB_PORT=5432

# Redis Configuration
REDIS_URL=redis://localhost:6379/

# Security
SECRET_KEY=your-super-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# AI Services
DEEPGRAM_API_KEY=your-deepgram-api-key
GROQ_API_KEY=your-groq-api-key
GROQ_MODEL=llama-3.3-70b-versatile

# Server Configuration
HOST=0.0.0.0
PORT=8000
LOG_LEVEL=debug
RELOAD=true
DEBUG=True

# CORS
FRONTEND_URL=http://localhost:8080
```

## 📚 API Documentation

### Authentication Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/login/` | User authentication |
| GET | `/users/me/` | Get current user profile |
| GET | `/admin/users/` | List all users (admin only) |
| PUT | `/admin/users/{username}/toggle-active/` | Toggle user status |

### Chat Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/chat/` | List user's chats |
| POST | `/chat/` | Create new chat |
| GET | `/chat/{chat_id}/` | Get specific chat |
| GET | `/chat/{chat_id}/transcripts/` | Get chat transcripts |
| PUT | `/chat/{chat_id}/update-name/` | Update chat name |
| DELETE | `/chat/{chat_id}/` | Delete chat |

### Prompt Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/prompts/` | Get system prompts |
| POST | `/prompts/` | Create new prompt |
| PUT | `/prompts/{prompt_id}/` | Update prompt |
| DELETE | `/prompts/{prompt_id}/` | Delete prompt |

### WebSocket Endpoints

| Endpoint | Description |
|----------|-------------|
| `/ws/transcribe/{chat_id}?token={jwt_token}` | Real-time voice transcription |

## 🗄️ Database Models

### User Model
```python
class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(unique=True, index=True)
    email: str = Field(unique=True, index=True)
    hashed_password: str
    is_active: bool = Field(default=True)
    is_admin: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
```

### Chat Model
```python
class Chat(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    user_id: int = Field(foreign_key="user.id")
    last_used_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
```

### SystemPrompt Model
```python
class SystemPrompt(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    description: str
    content: str
    language: str = Field(default="en")
    is_active: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
```

## 🔐 Security Features

### Authentication
- JWT-based authentication
- Password hashing with bcrypt
- Token expiration handling
- Role-based access control

### Data Protection
- Input validation with Pydantic
- SQL injection prevention
- CORS configuration
- Environment variable security

### API Security
- Rate limiting
- Request validation
- Error handling
- Logging and monitoring

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=backend

# Run specific test file
pytest tests/test_auth.py

# Run with verbose output
pytest -v
```

### Test Structure
```
tests/
├── test_auth.py          # Authentication tests
├── test_chat.py          # Chat functionality tests
├── test_prompts.py       # Prompt management tests
├── test_websocket.py     # WebSocket tests
└── conftest.py          # Test configuration
```

## 📊 Performance Optimization

### Database
- Connection pooling
- Query optimization
- Indexed fields
- Efficient migrations

### Caching
- Redis for session storage
- Response caching
- Database query caching

### Async Operations
- Async/await patterns
- Non-blocking I/O
- Concurrent request handling

## 🚀 Deployment

### Docker Deployment

```bash
# Build image
docker build -t evia-backend .

# Run container
docker run -d \
  --name evia-backend \
  -p 8000:8000 \
  -e DATABASE_URL=postgresql://... \
  -e REDIS_URL=redis://... \
  evia-backend
```

### Production Considerations

- Use production database
- Configure proper logging
- Set up monitoring
- Enable HTTPS
- Configure load balancing

## 🔧 Development Tools

### Code Quality
- Black for code formatting
- Flake8 for linting
- MyPy for type checking
- Pre-commit hooks

### Database Management
- Alembic for migrations
- SQLModel for ORM
- Database seeding scripts

### API Development
- FastAPI automatic documentation
- Swagger UI integration
- Request/response validation

## 📈 Monitoring & Logging

### Logging
- Structured logging with loguru
- Request/response logging
- Error tracking
- Performance metrics

### Health Checks
- Database connectivity
- Redis connectivity
- External service status
- System resource usage

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Run linting and tests
6. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](../LICENSE) file for details.

---

<div align="center">
  <p>Built with ❤️ using FastAPI and modern Python</p>
</div>