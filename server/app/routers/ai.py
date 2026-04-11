# server/app/routers/ai.py
import json
import re
import httpx
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from .. import crud, schemas, models
from ..database import get_db
from ..config import settings

router = APIRouter(prefix="/ai", tags=["ai"])

# Функция для формирования запроса к API
async def get_ai_response(message: str, history: List[models.AIMessage]):
    headers = {
        "Authorization": f"Bearer {settings.AI_API_KEY}",
        "Content-Type": "application/json"
    }
    
    # Формируем список сообщений для API
    messages = [{"role": "system", "content": "You are a helpful AI assistant that helps with task management. You can create tasks in the user's request."}]
    for msg in history[-10:]:  # Берем последние 10 сообщений для контекста
        messages.append({"role": msg.role, "content": msg.content})
    messages.append({"role": "user", "content": message})
    
    # Формируем тело запроса в зависимости от провайдера
    if settings.AI_PROVIDER == "yandex":
        payload = {
            "modelUri": f"gpt://{settings.AI_API_KEY.split('-')[0]}/{settings.AI_MODEL}",
            "completionOptions": {"stream": False, "temperature": 0.6, "maxTokens": "2000"},
            "messages": messages
        }
    elif settings.AI_PROVIDER == "gigachat":
        payload = {
            "model": "GigaChat", "messages": messages, "temperature": 0.7, "max_tokens": 1000
        }
    else:  # deepseek
        payload = {
            "model": "deepseek-chat", "messages": messages, "stream": False, "temperature": 0.7
        }
    
    async with httpx.AsyncClient() as client:
        response = await client.post(settings.AI_API_URL, headers=headers, json=payload, timeout=30.0)
        response.raise_for_status()
        data = response.json()
    
    # Парсим ответ в зависимости от провайдера
    if settings.AI_PROVIDER == "yandex":
        return data["result"]["alternatives"][0]["message"]["text"]
    elif settings.AI_PROVIDER == "gigachat":
        return data["choices"][0]["message"]["content"]
    else:
        return data["choices"][0]["message"]["content"]

# Функция для парсинга JSON и создания задач
def parse_and_create_tasks(ai_response: str, db: Session):
    json_match = re.search(r'\{.*"action":\s*"create_tasks".*\}', ai_response, re.DOTALL)
    if json_match:
        try:
            data = json.loads(json_match.group())
            if data.get("action") == "create_tasks":
                created_tasks = []
                for task_data in data.get("tasks", []):
                    new_task = schemas.TaskCreate(
                        title=task_data.get("title"),
                        description=task_data.get("description"),
                        priority=task_data.get("priority", "medium"),
                        category=task_data.get("category", "other")
                    )
                    crud.create_task(db, new_task)
                    created_tasks.append(new_task.title)
                if created_tasks:
                    return f"✅ Созданы задачи: {', '.join(created_tasks)}."
        except json.JSONDecodeError:
            print("Failed to parse JSON from AI response")
    return ai_response

@router.get("/messages", response_model=List[schemas.AIMessageResponse])
def get_messages(skip: int = 0, limit: int = 50, db: Session = Depends(get_db)):
    return crud.get_ai_messages(db, skip=skip, limit=limit)

@router.post("/chat", response_model=schemas.AIMessageResponse)
async def chat(request: schemas.AIChatRequest, db: Session = Depends(get_db)):
    # 1. Сохраняем сообщение пользователя
    user_message = models.AIMessage(role="user", content=request.message)
    db.add(user_message)
    db.commit()
    db.refresh(user_message)

    # 2. Получаем историю и ответ от AI
    history_messages = db.query(models.AIMessage).order_by(models.AIMessage.created_at).limit(10).all()
    try:
        ai_response_text = await get_ai_response(request.message, history_messages)
    except Exception as e:
        print(f"AI API error: {e}")
        ai_response_text = "⚠️ Ошибка подключения к AI-сервису. Проверьте API-ключ и настройки."

    # 3. Парсим ответ и создаем задачи
    final_response = parse_and_create_tasks(ai_response_text, db)

    # 4. Сохраняем ответ ассистента
    ai_message = models.AIMessage(role="assistant", content=final_response)
    db.add(ai_message)
    db.commit()
    db.refresh(ai_message)

    return ai_message