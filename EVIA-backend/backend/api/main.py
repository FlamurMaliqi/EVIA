import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routes.authentication import authentication_router
from .routes.websocket import websocket_router
from .routes.users import users_router
from .routes.prompts import prompts_router
from .routes.chats import chat_router

origins = [ 
    os.getenv("FRONTEND_URL"),
    "http://localhost:8080",
    "http://localhost:5173",
    "https://frontend.livelydesert-1db1c46d.westeurope.azurecontainerapps.io",
    "https://preview--react-redux-rebuild-it.lovable.app"
]

app = FastAPI(debug=os.getenv("DEBUG", False))

# Add CORS middleware before including routers
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],  # Allow all methods
    allow_headers=["*"],  # Allow all headers
    expose_headers=["*"],
    max_age=3600
)

app.include_router(authentication_router)
app.include_router(websocket_router)
app.include_router(users_router)
app.include_router(prompts_router)
app.include_router(chat_router)