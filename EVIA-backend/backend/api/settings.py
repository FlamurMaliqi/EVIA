import os

import redis.asyncio as redis
from groq import AsyncGroq
from passlib.context import CryptContext
from fastapi.security import OAuth2PasswordBearer

DATABASE_URL = os.environ.get('DB_URL') or os.environ.get('DATABASE_URL', 'postgresql+asyncpg://localhost:5432/evia_local')
print(DATABASE_URL)

STATICFILES_DIR = "static"
os.makedirs(STATICFILES_DIR, exist_ok=True)

# Redis configuration
REDIS_URL = os.environ['REDIS_URL']

REDIS_CLIENT = redis.from_url(REDIS_URL, decode_responses=False)

MAX_CACHE_DURATION = 60

PWD_CONTEXT = CryptContext(schemes=["bcrypt"], deprecated="auto")
OAUTH2_SCHEME = OAuth2PasswordBearer(tokenUrl="token")
SECRET_KEY = os.environ["SECRET_KEY"]
ALGORITHM = os.environ["ALGORITHM"]
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.environ["ACCESS_TOKEN_EXPIRE_MINUTES"])

GROQ_CLIENT = AsyncGroq(api_key=os.environ["GROQ_API_KEY"])
GROQ_MODEL = os.environ["GROQ_MODEL"]
