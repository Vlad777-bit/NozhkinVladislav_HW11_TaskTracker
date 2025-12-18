from datetime import date
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Task
from app.models.task import TaskStatus


def escape_like(value: str, escape_char: str = "\\") -> str:
    # Экранируем спецсимволы LIKE: %, _ и сам escape_char
    return (
        value.replace(escape_char, escape_char * 2)
        .replace("%", escape_char + "%")
        .replace("_", escape_char + "_")
    )


async def create_task(
    session: AsyncSession,
    user_id: UUID,
    title: str,
    description: str | None,
    due_date: date | None,
) -> Task:
    task = Task(user_id=user_id, title=title, description=description, due_date=due_date)
    session.add(task)
    await session.commit()
    await session.refresh(task)
    return task


async def get_task(session: AsyncSession, user_id: UUID, task_id: UUID) -> Task:
    res = await session.execute(select(Task).where(and_(Task.id == task_id, Task.user_id == user_id)))
    task = res.scalar_one_or_none()
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return task


async def list_tasks(
    session: AsyncSession,
    user_id: UUID,
    status_filter: TaskStatus | None = None,
    q: str | None = None,
    due_from: date | None = None,
    due_to: date | None = None,
    limit: int = 50,
    offset: int = 0,
) -> list[Task]:
    stmt = select(Task).where(Task.user_id == user_id)

    if status_filter:
        stmt = stmt.where(Task.status == status_filter)

    if q:
        # Безопасно: параметризация ORM + экранирование LIKE-спецсимволов
        pattern = f"%{escape_like(q)}%"
        stmt = stmt.where(Task.title.ilike(pattern, escape="\\"))

    if due_from:
        stmt = stmt.where(Task.due_date >= due_from)

    if due_to:
        stmt = stmt.where(Task.due_date <= due_to)

    stmt = stmt.order_by(Task.created_at.desc()).limit(limit).offset(offset)
    res = await session.execute(stmt)
    return list(res.scalars().all())


async def update_task(session: AsyncSession, task: Task, updates: dict) -> Task:
    allowed = {"title", "description", "due_date"}
    for key, value in updates.items():
        if key in allowed:
            setattr(task, key, value)

    await session.commit()
    await session.refresh(task)
    return task


async def set_task_status(session: AsyncSession, task: Task, status_value: TaskStatus) -> Task:
    task.status = status_value
    await session.commit()
    await session.refresh(task)
    return task


async def delete_task(session: AsyncSession, task: Task) -> None:
    await session.delete(task)
    await session.commit()
