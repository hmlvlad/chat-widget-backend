# ChatWidget Backend

Встраиваемый ИИ-чат для сайтов. FastAPI + SQLite + Groq API.

## Быстрый старт

```bash
# 1. Создать .env файл
cp .env.example .env
# Отредактировать GROQ_API_KEY

# 2. Запустить
docker compose up -d --build

# 3. Открыть Swagger
http://localhost:8000/docs
```

## API Endpoints

| Метод | Путь | Описание |
|-------|------|----------|
| POST | `/api/auth/register` | Регистрация |
| POST | `/api/auth/login` | Авторизация |
| GET | `/api/auth/me` | Профиль |
| POST | `/api/widgets/` | Создать виджет |
| GET | `/api/widgets/` | Список виджетов |
| GET | `/api/widgets/{id}` | Детали виджета |
| PATCH | `/api/widgets/{id}` | Обновить виджет |
| DELETE | `/api/widgets/{id}` | Удалить виджет |
| GET | `/api/widgets/{id}/embed` | Embed-скрипт |
| POST | `/api/chat/` | Отправить сообщение |
| GET | `/api/chat/public/{id}.js` | JS-виджет (публичный) |
| POST | `/api/documents/{widget_id}` | Загрузить документ |
| GET | `/api/documents/{widget_id}` | Список документов |
| DELETE | `/api/documents/{widget_id}/{doc_id}` | Удалить документ |

## Переменные окружения

```
GROQ_API_KEY=your_key
SECRET_KEY=your_secret
DATABASE_URL=sqlite:///./chatwidget.db
TRIAL_REQUESTS_LIMIT=50
TRIAL_DAYS_LIMIT=3
```
