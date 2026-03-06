from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from typing import List
import logging
import models
import schemas
import auth
from database import get_db

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/register", response_model=schemas.UserResponse, status_code=201)
def register(user_data: schemas.UserCreate, db: Session = Depends(get_db)):
    try:
        # Проверка уникальности
        if db.query(models.User).filter(models.User.email == user_data.email).first():
            raise HTTPException(status_code=400, detail="Email уже существует")
        
        if db.query(models.User).filter(models.User.username == user_data.username).first():
            raise HTTPException(status_code=400, detail="Имя пользователя уже существует")
        
        # Создание пользователя
        hashed = auth.get_password_hash(user_data.password)
        user = models.User(
            email=user_data.email,
            username=user_data.username,
            password_hash=hashed
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        
        return user
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Ошибка при регистрации: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Ошибка при регистрации: {str(e)}")

@router.post("/login", response_model=schemas.Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    try:
        user = auth.authenticate_user(db, form_data.username, form_data.password)
        if not user:
            raise HTTPException(status_code=401, detail="Неверный email или пароль")
        
        access_token = auth.create_access_token(data={"sub": user.username})
        return {"access_token": access_token, "token_type": "bearer"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Ошибка при входе: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Ошибка при входе: {str(e)}")

@router.post("/logout")
def logout(current_user: models.User = Depends(auth.get_current_user)):
    return {"detail": "Успешный выход из системы"}

@router.get("/topics", response_model=List[schemas.TopicWithDetails])
def get_topics(db: Session = Depends(get_db)):
    topics = db.query(models.Topic).order_by(models.Topic.created_at.desc()).all()
    result = []
    for topic in topics:
        result.append(schemas.TopicWithDetails(
            id=topic.id,
            title=topic.title,
            username=topic.author.username,
            message_count=len(topic.posts),
            created_at=topic.created_at
        ))
    return result

@router.post("/topics", response_model=schemas.TopicResponse, status_code=201)
def create_topic(
    topic_data: schemas.TopicCreate,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    topic = models.Topic(
        title=topic_data.title,
        content=topic_data.content,
        author_id=current_user.id
    )
    db.add(topic)
    db.commit()
    db.refresh(topic)
    return topic

@router.get("/topics/{topic_id}", response_model=schemas.TopicWithPosts)
def get_topic(topic_id: int, db: Session = Depends(get_db)):
    topic = db.query(models.Topic).filter(models.Topic.id == topic_id).first()
    if not topic:
        raise HTTPException(status_code=404, detail="Тема не найдена")
    
    posts = []
    for post in topic.posts:
        posts.append(schemas.PostWithAuthor(
            id=post.id,
            content=post.content,
            author_id=post.author_id,
            topic_id=post.topic_id,
            created_at=post.created_at,
            username=post.author.username
        ))
    
    return schemas.TopicWithPosts(
        id=topic.id,
        title=topic.title,
        content=topic.content,
        author_id=topic.author_id,
        created_at=topic.created_at,
        updated_at=topic.updated_at,
        username=topic.author.username,
        posts=posts
    )

@router.post("/topics/{topic_id}/posts", response_model=schemas.PostWithAuthor, status_code=201)
def create_post(
    topic_id: int,
    post_data: schemas.PostCreate,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    topic = db.query(models.Topic).filter(models.Topic.id == topic_id).first()
    if not topic:
        raise HTTPException(status_code=404, detail="Тема не найдена")
    
    post = models.Post(
        content=post_data.content,
        topic_id=topic_id,
        author_id=current_user.id
    )
    db.add(post)
    db.commit()
    db.refresh(post)
    
    return schemas.PostWithAuthor(
        id=post.id,
        content=post.content,
        author_id=post.author_id,
        topic_id=post.topic_id,
        created_at=post.created_at,
        username=current_user.username
    )
