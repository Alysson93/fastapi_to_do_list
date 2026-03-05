from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, EmailStr

from src.models.entities import TodoState


class TodoRequest(BaseModel):
    title: str
    description: str
    state: TodoState


class TodoResponse(BaseModel):
    id: UUID
    title: str
    description: str
    state: TodoState
    created_at: datetime
    updated_at: datetime


class Token(BaseModel):
    access_token: str
    token_type: str


class UserRequest(BaseModel):
    username: str
    password: str
    first_name: str
    last_name: str
    email: EmailStr
    phone: str


class UserResponse(BaseModel):
    id: UUID
    username: str
    first_name: str
    last_name: str
    email: EmailStr
    phone: str
    created_at: datetime
    updated_at: datetime
