from datetime import datetime
from http import HTTPStatus
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select

from src.db import AsyncSession, get_session
from src.models.DTOs import UserRequest, UserResponse
from src.models.entities import User
from src.security import get_current_user, get_password_hash

T_SESSION = Annotated[AsyncSession, Depends(get_session)]
T_USER = Annotated[User, Depends(get_current_user)]

router = APIRouter(prefix="/users", tags=["users"])


@router.post("/", status_code=HTTPStatus.CREATED, response_model=UserResponse)
async def create_user(session: T_SESSION, data: UserRequest):
    user = await session.scalar(
        select(User).where(
            (User.username == data.username) | (User.email == data.email)
        )
    )
    if user:
        raise HTTPException(
            status_code=HTTPStatus.BAD_REQUEST, detail="User already exists"
        )
    user = User(
        username=data.username,
        password=get_password_hash(data.password),
        first_name=data.first_name,
        last_name=data.last_name,
        email=data.email,
        phone=data.phone,
    )
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user


@router.put("/{id}", response_model=UserResponse)
async def update_user(session: T_SESSION, user: T_USER, id: UUID, data: UserRequest):
    if user.id != id:
        raise HTTPException(
            status_code=HTTPStatus.FORBIDDEN, detail="Not enough permissions"
        )
    exists = await session.scalars(
        select(User).where(
            (
                (User.username == data.username)
                | (User.email == data.email) & (User.id != user.id)
            )
        )
    )
    exists = exists.all()
    if len(exists) > 0:
        raise HTTPException(
            status_code=HTTPStatus.BAD_REQUEST, detail="User already exists"
        )
    user.username = data.username
    user.password = get_password_hash(data.password)
    user.first_name = data.first_name
    user.last_name = data.last_name
    user.email = data.email
    user.phone = data.phone
    user.updated_at = datetime.now()
    await session.commit()
    session.refresh(user)
    return user


@router.delete("/{id}", status_code=HTTPStatus.NO_CONTENT)
async def delete_user(session: T_SESSION, user: T_USER, id: UUID):
    if user.id != id:
        raise HTTPException(
            status_code=HTTPStatus.FORBIDDEN, detail="Not enough permissions"
        )
    await session.delete(user)
    await session.commit()
    return user
