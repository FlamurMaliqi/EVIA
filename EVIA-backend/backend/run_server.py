import uvicorn
import os
# Import the FastAPI app object
# This import will trigger the database-dependent code *after* migrations ran
# from api.main import app 

if __name__ == "__main__":
    print("run_server.py: Starting Uvicorn...")
    # Use environment variables for host/port if available, otherwise defaults
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 80))
    log_level = os.getenv("LOG_LEVEL", "debug")
    # Enable auto-reload for local development if specified
    reload = os.getenv("RELOAD", "false").lower() == "true"
    
    uvicorn.run("api.main:app", host=host, port=port, log_level=log_level, reload=reload) 