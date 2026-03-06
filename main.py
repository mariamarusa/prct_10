from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.utils import get_openapi
from fastapi.openapi.models import OAuthFlows as OAuthFlowsModel
from fastapi.openapi.models import OAuthFlowPassword
from fastapi.security import OAuth2PasswordBearer
from database import engine
import models
import routers

# Создаем таблицы в базе данных
models.Base.metadata.create_all(bind=engine)

# Создаем приложение
app = FastAPI(
    title="Форум API",
    description="Серверная часть для онлайн-форума",
    version="1.0.0",
    swagger_ui_init_oauth={
        "clientId": "string",
        "clientSecret": "string",
        "usePkceWithAuthorizationCodeGrant": True,
    }
)

# Подключаем CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Настраиваем OpenAPI схему для правильной работы Authorize
def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    
    openapi_schema = get_openapi(
        title="Форум API",
        version="1.0.0",
        description="Серверная часть для онлайн-форума",
        routes=app.routes,
    )
    
    # Добавляем схему безопасности
    openapi_schema["components"]["securitySchemes"] = {
        "OAuth2PasswordBearer": {
            "type": "oauth2",
            "flows": {
                "password": {
                    "tokenUrl": "/login",
                    "scopes": {}
                }
            }
        }
    }
    
    # Добавляем глобальную security
    openapi_schema["security"] = [{"OAuth2PasswordBearer": []}]
    
    app.openapi_schema = openapi_schema
    return app.openapi_schema

app.openapi = custom_openapi

# Подключаем роутер
app.include_router(routers.router)

@app.get("/")
def root():
    return {"message": "Добро пожаловать в API форума! Перейдите к /docs для документации"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}
