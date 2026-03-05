from datetime import datetime
from enum import Enum
from uuid import UUID, uuid4

from sqlalchemy import DateTime, ForeignKey, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column, registry, relationship


class TodoState(str, Enum):
    draft = "draft"
    todo = "todo"
    doing = "doing"
    done = "done"
    trash = "trash"


table_registry = registry()


@table_registry.mapped_as_dataclass
class User:
    __tablename__ = "users"

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4, init=False)
    username: Mapped[str] = mapped_column(String(14), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String(250), nullable=False)
    first_name: Mapped[str] = mapped_column(String(20), nullable=True)
    last_name: Mapped[str] = mapped_column(String(80), nullable=True)
    email: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    phone: Mapped[str] = mapped_column(String(20), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now(), init=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now(), init=False
    )
    todos: Mapped[list["Todo"]] = relationship(
        init=False, cascade="all, delete-orphan", lazy="selection"
    )


@table_registry.mapped_as_dataclass
class Todo:
    __tablename__ = "todos"

    id: Mapped[UUID] = mapped_column(Uuid, init=False, primary_key=True, default=uuid4)
    title: Mapped[str] = mapped_column(String(30), nullable=False)
    description: Mapped[str] = mapped_column(String(250), nullable=True)
    state: Mapped[TodoState] = mapped_column(String(10))
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now(), init=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now(), init=False
    )
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"))
