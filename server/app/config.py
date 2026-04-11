import os
from pathlib import Path

class Settings:
    BASE_DIR = Path(__file__).resolve().parent.parent
    DATABASE_URL = f"sqlite:///{BASE_DIR}/taskell.db"
    SECRET_KEY = os.getenv("TASKELL_SECRET_KEY", "dev-secret-key-change-in-production")
    DEBUG = os.getenv("DEBUG", "True").lower() == "true"
    
    AI_PROVIDER = os.getenv("AI_PROVIDER", "")  
    AI_API_KEY = os.getenv("AI_API_KEY", "")
    AI_API_URL = os.getenv("AI_API_URL", "")
    AI_MODEL = os.getenv("AI_MODEL", "")

settings = Settings()