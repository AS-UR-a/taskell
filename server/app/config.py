import os
from pathlib import Path

class Settings:
    BASE_DIR = Path(__file__).resolve().parent.parent
    DATABASE_URL = f"sqlite:///{BASE_DIR}/taskell.db"
    SECRET_KEY = os.getenv("TASKELL_SECRET_KEY", "dev-secret-key-change-in-production")
    DEBUG = os.getenv("DEBUG", "True").lower() == "true"
    
    AI_PROVIDER = os.getenv("AI_PROVIDER", "yandex")  # 'yandex', 'gigachat', 'deepseek'
    AI_API_KEY = os.getenv("AI_API_KEY", "ВАШ_API_КЛЮЧ")
    AI_API_URL = os.getenv("AI_API_URL", "https://llm.api.cloud.yandex.net/foundationModels/v1/completion")
    AI_MODEL = os.getenv("AI_MODEL", "yandexgpt/lite")  # Модель по умолчанию для Yandex

settings = Settings()