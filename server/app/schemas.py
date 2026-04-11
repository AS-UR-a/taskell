from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from typing import Optional, List

# Task schemas
class TaskBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    due_date: Optional[datetime] = None
    priority: str = "medium"
    category: str = "other"
    eisenhower: str = "noturgent-important"
    size_135: str = "medium"

class TaskCreate(TaskBase):
    pass

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    due_date: Optional[datetime] = None
    priority: Optional[str] = None
    eisenhower: Optional[str] = None
    size_135: Optional[str] = None
    completed: Optional[bool] = None

class TaskResponse(TaskBase):
    id: int
    completed: bool
    completed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    model_config = ConfigDict(from_attributes=True)

# Tag schemas
class TagBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=50)
    color: str = "#4a5568"

class TagCreate(TagBase):
    pass

class TagResponse(TagBase):
    id: int
    
    model_config = ConfigDict(from_attributes=True)

# Profile schemas
class ProfileBase(BaseModel):
    name: str = "Пользователь"
    email: Optional[str] = None
    language: str = "ru"
    avatar_color: str = "#4f46e5"

class ProfileUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    language: Optional[str] = None
    avatar_color: Optional[str] = None

class ProfileResponse(ProfileBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    model_config = ConfigDict(from_attributes=True)

# Stats schemas
class StatsResponse(BaseModel):
    total_tasks: int
    completed_tasks: int
    completion_rate: float
    current_streak: int
    longest_streak: int
    weekly_completed: List[int]  # 7 days
    weekly_created: List[int]    # 7 days

class EisenhowerStats(BaseModel):
    urgent_important: int
    not_urgent_important: int
    urgent_not_important: int
    not_urgent_not_important: int

class Size135Stats(BaseModel):
    big: int
    medium: int
    small: int

# AI schemas
class AIMessageBase(BaseModel):
    content: str

class AIMessageResponse(BaseModel):
    id: int
    role: str
    content: str
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

class AIChatRequest(BaseModel):
    message: str
    history: Optional[List[AIMessageResponse]] = None