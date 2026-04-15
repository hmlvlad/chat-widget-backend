from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr


# --- Auth ---
class UserCreate(BaseModel):
    email: str
    password: str
    name: Optional[str] = None


class UserResponse(BaseModel):
    id: str
    email: str
    name: Optional[str]
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# --- Widget ---
class WidgetCreate(BaseModel):
    name: str
    agent_type: str = "support"
    system_prompt: str = ""
    welcome_message: str = "Чем могу помочь?"
    primary_color: str = "#3B82F6"
    position: str = "bottom-right"
    api_key: Optional[str] = None


class WidgetUpdate(BaseModel):
    name: Optional[str] = None
    agent_type: Optional[str] = None
    system_prompt: Optional[str] = None
    welcome_message: Optional[str] = None
    primary_color: Optional[str] = None
    position: Optional[str] = None
    is_active: Optional[bool] = None
    api_key: Optional[str] = None


class WidgetResponse(BaseModel):
    id: str
    owner_id: str
    name: str
    agent_type: str
    system_prompt: str
    welcome_message: str
    primary_color: str
    position: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class EmbedScript(BaseModel):
    widget_id: str
    script: str


# --- Chat ---
class ChatRequest(BaseModel):
    widget_id: str
    session_id: str
    message: str


class ChatResponse(BaseModel):
    reply: str
    session_id: str
    widget_id: str


# --- Document / RAG ---
class DocumentUploadResponse(BaseModel):
    id: str
    filename: str
    file_type: str
    widget_id: str
    created_at: datetime

    class Config:
        from_attributes = True
