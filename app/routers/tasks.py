from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.models import User
from app.models.task import TaskStatus
from app.schemas import TaskCreate, TaskRead, TaskStatusUpdate, TaskUpdate
from app.services.deps import get_current_user
from app.services.tasks import (
    create_task,
    delete_task,
    get_task,
    list_tasks,
    set_task_status,
    update_task,
)

router = APIRouter(prefix="/tasks")


@router.post("", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
async def create_task_endpoint(
    payload: TaskCreate,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> TaskRead:
    task = await create_task(
        session,
        user_id=current_user.id,
        title=payload.title,
        description=payload.description,
        due_date=payload.due_date,
    )
    return TaskRead.model_validate(task)


@router.get("", response_model=list[TaskRead])
async def list_tasks_endpoint(
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
    status_filter: TaskStatus | None = Query(default=None, alias="status"),
    q: str | None = Query(default=None, min_length=1, max_length=200),
    due_from: date | None = Query(default=None),
    due_to: date | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> list[TaskRead]:
    tasks = await list_tasks(
        session,
        user_id=current_user.id,
        status_filter=status_filter,
        q=q,
        due_from=due_from,
        due_to=due_to,
        limit=limit,
        offset=offset,
    )
    return [TaskRead.model_validate(t) for t in tasks]


@router.get("/{task_id}", response_model=TaskRead)
async def get_task_endpoint(
    task_id: UUID,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> TaskRead:
    task = await get_task(session, user_id=current_user.id, task_id=task_id)
    return TaskRead.model_validate(task)


@router.patch("/{task_id}", response_model=TaskRead)
async def update_task_endpoint(
    task_id: UUID,
    payload: TaskUpdate,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> TaskRead:
    task = await get_task(session, user_id=current_user.id, task_id=task_id)

    updates = payload.model_dump(exclude_unset=True)
    task = await update_task(session, task, updates=updates)

    return TaskRead.model_validate(task)


@router.patch("/{task_id}/status", response_model=TaskRead)
async def set_status_endpoint(
    task_id: UUID,
    payload: TaskStatusUpdate,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> TaskRead:
    task = await get_task(session, user_id=current_user.id, task_id=task_id)
    task = await set_task_status(session, task, payload.status)
    return TaskRead.model_validate(task)


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task_endpoint(
    task_id: UUID,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> None:
    task = await get_task(session, user_id=current_user.id, task_id=task_id)
    await delete_task(session, task)
