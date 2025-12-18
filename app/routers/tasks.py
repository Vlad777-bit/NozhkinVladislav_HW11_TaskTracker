from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.models.task import TaskStatus
from app.schemas import TaskCreate, TaskRead, TaskStatusUpdate, TaskUpdate
from app.services.deps import get_current_user_id
from app.services.tasks import (
    create_task,
    delete_task,
    get_task,
    list_tasks,
    set_task_status,
    update_task,
)
from app.services.users import get_user

router = APIRouter(prefix="/tasks")


@router.post("", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
async def create_task_endpoint(
    payload: TaskCreate,
    session: AsyncSession = Depends(get_session),
    user_id: UUID = Depends(get_current_user_id),
) -> TaskRead:
    user = await get_user(session, user_id)
    if not user:
        # 404 чтобы не раскрывать детали (позже будет JWT)
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="User not found")

    task = await create_task(session, user_id=user_id, title=payload.title, description=payload.description, due_date=payload.due_date)
    return TaskRead.model_validate(task)


@router.get("", response_model=list[TaskRead])
async def list_tasks_endpoint(
    session: AsyncSession = Depends(get_session),
    user_id: UUID = Depends(get_current_user_id),
    status_filter: TaskStatus | None = Query(default=None, alias="status"),
    q: str | None = Query(default=None, min_length=1, max_length=200),
    due_from: date | None = Query(default=None),
    due_to: date | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> list[TaskRead]:
    tasks = await list_tasks(
        session,
        user_id=user_id,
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
    user_id: UUID = Depends(get_current_user_id),
) -> TaskRead:
    task = await get_task(session, user_id=user_id, task_id=task_id)
    return TaskRead.model_validate(task)


@router.patch("/{task_id}", response_model=TaskRead)
async def update_task_endpoint(
    task_id: UUID,
    payload: TaskUpdate,
    session: AsyncSession = Depends(get_session),
    user_id: UUID = Depends(get_current_user_id),
) -> TaskRead:
    task = await get_task(session, user_id=user_id, task_id=task_id)
    task = await update_task(session, task, title=payload.title, description=payload.description, due_date=payload.due_date)
    return TaskRead.model_validate(task)


@router.patch("/{task_id}/status", response_model=TaskRead)
async def set_status_endpoint(
    task_id: UUID,
    payload: TaskStatusUpdate,
    session: AsyncSession = Depends(get_session),
    user_id: UUID = Depends(get_current_user_id),
) -> TaskRead:
    task = await get_task(session, user_id=user_id, task_id=task_id)
    task = await set_task_status(session, task, payload.status)
    return TaskRead.model_validate(task)


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task_endpoint(
    task_id: UUID,
    session: AsyncSession = Depends(get_session),
    user_id: UUID = Depends(get_current_user_id),
) -> None:
    await delete_task(session, user_id=user_id, task_id=task_id)
