from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional, List

# Пользователи
class UserCreate(BaseModel):
    email: EmailStr
    username: str
    password: str  # без ограничений

class UserResponse(BaseModel):
    id: int
    email: str
    username: str
    created_at: datetime
    
    class Config:
        from_attributes = True

# Токен
class Token(BaseModel):
    access_token: str
    token_type: str

# Темы
class TopicCreate(BaseModel):
    title: str
    content: str

class TopicResponse(BaseModel):
    id: int
    title: str
    content: str
    author_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class TopicWithDetails(BaseModel):
    id: int
    title: str
    username: str
    message_count: int
    created_at: datetime

# Сообщения
class PostCreate(BaseModel):
    content: str

class PostResponse(BaseModel):
    id: int
    content: str
    author_id: int
    topic_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class PostWithAuthor(PostResponse):
    username: str

class TopicWithPosts(TopicResponse):
    username: str
    posts: List[PostWithAuthor] = []
