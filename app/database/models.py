import uuid
from datetime import datetime

from sqlalchemy import Column, String, Integer, Boolean, DateTime, Text, JSON, ForeignKey
from sqlalchemy.orm import relationship

from app.database.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    email = Column(String, unique=True, nullable=False, index=True)
    hashed_password = Column(String, nullable=False)
    name = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    widgets = relationship("Widget", back_populates="owner")


class Widget(Base):
    __tablename__ = "widgets"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    owner_id = Column(String, ForeignKey("users.id"), nullable=False)
    name = Column(String, nullable=False)
    agent_type = Column(String, default="support")  # support, sales, custom
    system_prompt = Column(Text, default="")
    welcome_message = Column(String, default="Чем могу помочь?")
    primary_color = Column(String, default="#3B82F6")
    position = Column(String, default="bottom-right")  # bottom-right, bottom-left
    is_active = Column(Boolean, default=True)
    api_key = Column(String, nullable=True)  # client's own API key (optional)
    created_at = Column(DateTime, default=datetime.utcnow)

    owner = relationship("User", back_populates="widgets")
    conversations = relationship("Conversation", back_populates="widget")


class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    widget_id = Column(String, ForeignKey("widgets.id"), nullable=False)
    session_id = Column(String, nullable=False, index=True)
    messages = Column(JSON, default=list)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    widget = relationship("Widget", back_populates="conversations")


class Document(Base):
    __tablename__ = "documents"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    widget_id = Column(String, ForeignKey("widgets.id"), nullable=False)
    filename = Column(String, nullable=False)
    file_type = Column(String, nullable=False)  # pdf, txt, md, docx
    content = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
