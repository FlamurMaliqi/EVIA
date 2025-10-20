#!/bin/bash
echo "🚀 Starting EVIA Backend..."
cd EVIA-backend/backend
source ../venv/bin/activate
export DATABASE_URL="postgresql+asyncpg://flamurmaliqi@localhost:5432/evia_local"
export REDIS_URL="redis://localhost:6379/"
export DEBUG=True
export SECRET_KEY="local-development-secret-key-change-in-production"
export ALGORITHM="HS256"
export ACCESS_TOKEN_EXPIRE_MINUTES=30
export DEEPGRAM_API_KEY="your-deepgram-api-key-here"
export GROQ_API_KEY="your-groq-api-key-here"
export GROQ_MODEL="llama-3.3-70b-versatile"
export FRONTEND_URL="http://localhost:8080"
export BACKEND_WS_PORT=5001
export HOST=0.0.0.0
export PORT=8000
export LOG_LEVEL=debug
export RELOAD=true
python run_server.py
