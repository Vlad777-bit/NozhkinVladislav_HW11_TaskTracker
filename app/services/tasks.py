from datetime import date
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import and_, delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Task
from app.models.task import TaskStatus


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
        # ILIKE безопасен (параметризация ORM), это не строковая конкатенация SQL
        stmt = stmt.where(Task.title.ilike(f"%{q}%"))

    if due_from:
        stmt = stmt.where(Task.due_date >= due_from)

    if due_to:
        stmt = stmt.where(Task.due_date <= due_to)

    stmt = stmt.order_by(Task.created_at.desc()).limit(limit).offset(offset)

    res = await session.execute(stmt)
    return list(res.scalars().all())


async def update_task(
    session: AsyncSession,
    task: Task,
    title: str | None,
    description: str | None,
    due_date: date | None,
) -> Task:
    if title is not None:
        task.title = title
    if description is not None:
        task.description = description
    if due_date is not None:
        task.due_date = due_date

    await session.commit()
    await session.refresh(task)
    return task


async def set_task_status(session: AsyncSession, task: Task, status_value: TaskStatus) -> Task:
    task.status = status_value
    await session.commit()
    await session.refresh(task)
    return task


async def delete_task(session: AsyncSession, user_id: UUID, task_id: UUID) -> None:
    res = await session.execute(delete(Task).where(and_(Task.id == task_id, Task.user_id == user_id)))
    await session.commit()
    if res.rowcount == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
