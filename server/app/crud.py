from sqlalchemy.orm import Session
from sqlalchemy import func, and_, desc
from datetime import datetime, timedelta, date
from typing import List, Optional
from . import models, schemas

# Task CRUD
def get_task(db: Session, task_id: int):
    return db.query(models.Task).filter(models.Task.id == task_id).first()

def get_tasks(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    completed: Optional[bool] = None,
    priority: Optional[str] = None,
    search: Optional[str] = None
):
    query = db.query(models.Task)
    
    if completed is not None:
        query = query.filter(models.Task.completed == completed)
    if priority:
        query = query.filter(models.Task.priority == priority)
    if search:
        query = query.filter(models.Task.title.contains(search))
    
    return query.order_by(desc(models.Task.created_at)).offset(skip).limit(limit).all()

def create_task(db: Session, task: schemas.TaskCreate):
    db_task = models.Task(**task.model_dump())
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    
    # Update daily stats
    update_daily_stats(db, datetime.now().date(), tasks_created=1)
    
    return db_task

def update_task(db: Session, task_id: int, task_update: schemas.TaskUpdate):
    db_task = get_task(db, task_id)
    if not db_task:
        return None
    
    update_data = task_update.model_dump(exclude_unset=True)
    
    # Handle completion
    if "completed" in update_data and update_data["completed"] and not db_task.completed:
        update_data["completed_at"] = datetime.now()
        update_daily_stats(db, datetime.now().date(), tasks_completed=1)
        update_streak(db)
    
    for field, value in update_data.items():
        setattr(db_task, field, value)
    
    db.commit()
    db.refresh(db_task)
    return db_task

def delete_task(db: Session, task_id: int):
    db_task = get_task(db, task_id)
    if db_task:
        db.delete(db_task)
        db.commit()
        return True
    return False

# Profile CRUD
def get_profile(db: Session):
    profile = db.query(models.Profile).first()
    if not profile:
        profile = models.Profile()
        db.add(profile)
        db.commit()
        db.refresh(profile)
    return profile

def update_profile(db: Session, profile_update: schemas.ProfileUpdate):
    profile = get_profile(db)
    update_data = profile_update.model_dump(exclude_unset=True)
    
    for field, value in update_data.items():
        setattr(profile, field, value)
    
    db.commit()
    db.refresh(profile)
    return profile

# Stats functions
def get_stats(db: Session) -> schemas.StatsResponse:
    total_tasks = db.query(models.Task).count()
    completed_tasks = db.query(models.Task).filter(models.Task.completed == True).count()
    completion_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
    
    streak = db.query(models.Streak).first()
    if not streak:
        streak = models.Streak()
        db.add(streak)
        db.commit()
        db.refresh(streak)
    
    # Weekly stats
    today = datetime.now().date()
    weekly_completed = []
    weekly_created = []
    
    for i in range(6, -1, -1):
        date_obj = today - timedelta(days=i)
        start_date = datetime.combine(date_obj, datetime.min.time())
        end_date = datetime.combine(date_obj + timedelta(days=1), datetime.min.time())
        
        stats = db.query(models.DailyStats).filter(
            models.DailyStats.date >= start_date,
            models.DailyStats.date < end_date
        ).first()
        
        weekly_completed.append(stats.tasks_completed if stats else 0)
        weekly_created.append(stats.tasks_created if stats else 0)
    
    return schemas.StatsResponse(
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        completion_rate=completion_rate,
        current_streak=streak.current_streak,
        longest_streak=streak.longest_streak,
        weekly_completed=weekly_completed,
        weekly_created=weekly_created
    )

def update_streak(db: Session):
    streak = db.query(models.Streak).first()
    if not streak:
        streak = models.Streak()
        db.add(streak)
        db.commit()
        db.refresh(streak)
    
    today = datetime.now().date()
    current_date = datetime.now()
    
    if streak.last_completion_date:
        last_date = streak.last_completion_date.date()
        if last_date == today - timedelta(days=1):
            streak.current_streak += 1
        elif last_date < today:
            streak.current_streak = 1
    else:
        streak.current_streak = 1
    
    streak.last_completion_date = current_date
    streak.longest_streak = max(streak.longest_streak, streak.current_streak)
    
    db.commit()

def update_daily_stats(db: Session, date_obj: date, tasks_completed: int = 0, tasks_created: int = 0):
    start_date = datetime.combine(date_obj, datetime.min.time())
    end_date = datetime.combine(date_obj + timedelta(days=1), datetime.min.time())
    
    stats = db.query(models.DailyStats).filter(
        models.DailyStats.date >= start_date,
        models.DailyStats.date < end_date
    ).first()
    
    if not stats:
        stats = models.DailyStats(date=start_date, tasks_completed=0, tasks_created=0, productivity_score=0.0)
        db.add(stats)
    
    # Ensure values are integers
    current_completed = stats.tasks_completed if stats.tasks_completed is not None else 0
    current_created = stats.tasks_created if stats.tasks_created is not None else 0
    
    stats.tasks_completed = current_completed + tasks_completed
    stats.tasks_created = current_created + tasks_created
    
    # Calculate productivity score (simple formula)
    stats.productivity_score = (stats.tasks_completed * 10) + (stats.tasks_created * 5)
    
    db.commit()

def get_eisenhower_stats(db: Session) -> schemas.EisenhowerStats:
    tasks = db.query(models.Task).filter(models.Task.completed == False).all()
    
    stats = schemas.EisenhowerStats(
        urgent_important=0,
        not_urgent_important=0,
        urgent_not_important=0,
        not_urgent_not_important=0
    )
    
    for task in tasks:
        if task.eisenhower == "urgent-important":
            stats.urgent_important += 1
        elif task.eisenhower == "noturgent-important":
            stats.not_urgent_important += 1
        elif task.eisenhower == "urgent-notimportant":
            stats.urgent_not_important += 1
        else:
            stats.not_urgent_not_important += 1
    
    return stats

def get_size135_stats(db: Session) -> schemas.Size135Stats:
    tasks = db.query(models.Task).filter(models.Task.completed == False).all()
    
    stats = schemas.Size135Stats(big=0, medium=0, small=0)
    
    for task in tasks:
        if task.size_135 == "big":
            stats.big += 1
        elif task.size_135 == "medium":
            stats.medium += 1
        elif task.size_135 == "small":
            stats.small += 1
    
    return stats

# AI Messages
def get_ai_messages(db: Session, skip: int = 0, limit: int = 50):
    return db.query(models.AIMessage).order_by(models.AIMessage.created_at).offset(skip).limit(limit).all()

def create_ai_message(db: Session, role: str, content: str):
    db_message = models.AIMessage(role=role, content=content)
    db.add(db_message)
    db.commit()
    db.refresh(db_message)
    return db_message