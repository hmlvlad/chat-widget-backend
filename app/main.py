from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config.settings import settings
from app.database.database import engine, Base
from app.modules.auth.router import router as auth_router
from app.modules.widgets.router import router as widgets_router
from app.modules.chat.router import router as chat_router
from app.modules.rag.router import router as rag_router

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="""
## ChatWidget API — Встраиваемый ИИ-чат для сайтов

### Возможности:
- **Auth** — регистрация, авторизация, JWT-токены
- **Widgets** — создание и настройка ИИ-виджетов
- **Chat** — отправка сообщений и получение ответов от ИИ
- **Documents** — загрузка базы знаний (.txt, .md, .pdf, .docx)

### Быстрый старт:
1. Зарегистрируйтесь через `POST /api/auth/register`
2. Войдите через `POST /api/auth/login`
3. Создайте виджет через `POST /api/widgets/`
4. Получите embed-скрипт через `GET /api/widgets/{{widget_id}}/embed`
5. Вставьте скрипт на свой сайт
""",
    contact={"name": "ChatWidget Support", "email": "support@chatwidget.ru"},
    license_info={"name": "MIT"},
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(auth_router)
app.include_router(widgets_router)
app.include_router(chat_router)
app.include_router(rag_router)


@app.get("/", tags=["Health"])
def health_check():
    """Health check endpoint. Returns API status."""
    return {"status": "ok", "service": settings.APP_NAME, "version": settings.APP_VERSION}
