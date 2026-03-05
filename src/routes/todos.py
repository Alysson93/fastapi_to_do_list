from datetime import datetime
from http import HTTPStatus
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select

from src.db import AsyncSession, get_session
from src.models.DTOs import TodoRequest, TodoResponse
from src.models.entities import Todo, User
from src.security import get_current_user

T_SESSION = Annotated[AsyncSession, Depends(get_session)]
T_USER = Annotated[User, Depends(get_current_user)]

router = APIRouter(prefix="/todos", tags=["todos"])


@router.post("/", status_code=HTTPStatus.CREATED, response_model=TodoResponse)
async def create_todo(session: T_SESSION, user: T_USER, data: TodoRequest):
    todo = Todo(title=data.title, description=data.description, state=data.state)
    session.add(todo)
    await session.commit()
    await session.refresh(todo)
    return todo


@router.get("/", response_model=list[TodoResponse])
async def get_todos(session: T_SESSION, user: T_USER, limit: int = 25, offset: int = 0):
    todos = await session.scalars(
        select(Todo).where(Todo.user_id == user.id).limit(limit).offset(offset)
    )
    return todos.all()


@router.get("/{id}", response_model=TodoResponse)
async def get_todo(session: T_SESSION, user: T_USER, id: UUID):
    todo = await session.scalar(select(Todo).where(Todo.id == id))
    if not todo:
        raise HTTPException(status_code=HTTPStatus.NOT_FOUND, detail="Task not found")
    if todo.user_id != user.id:
        raise HTTPException(
            status_code=HTTPStatus.FORBIDDEN, detail="Not enough permissions"
        )
    return todo


@router.put("/{id}", response_model=TodoResponse)
async def update_todo(session: T_SESSION, user: T_USER, id: UUID, data: TodoRequest):
    todo = await session.scalar(select(Todo).where(Todo.id == id))
    if not todo:
        raise HTTPException(status_code=HTTPStatus.NOT_FOUND, detail="Task not found")
    if todo.user_id != user.id:
        raise HTTPException(
            status_code=HTTPStatus.FORBIDDEN, detail="Not enough permissions"
        )
    todo.title = data.title
    todo.description = data.description
    todo.state = data.state
    todo.updated_at = datetime.now()
    await session.commit()
    session.refresh(todo)
    return todo


@router.delete("/{id}", status_code=HTTPStatus.NO_CONTENT)
async def delete_todo(session: T_SESSION, user: T_USER, id: UUID):
    todo = await session.scalar(select(Todo).where(Todo.id == id))
    if not todo:
        raise HTTPException(status_code=HTTPStatus.NOT_FOUND, detail="Task not found")
    if todo.user_id != user.id:
        raise HTTPException(
            status_code=HTTPStatus.FORBIDDEN, detail="Not enough permissions"
        )
    await session.delete(todo)
    await session.commit()
    return todo
