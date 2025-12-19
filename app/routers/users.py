from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.schemas import UserCreate, UserRead
from app.services.users import create_user

router = APIRouter(prefix="/users")


@router.post("", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def create_user_endpoint(payload: UserCreate, session: AsyncSession = Depends(get_session)) -> UserRead:
    try:
        user = await create_user(session, email=str(payload.email), password=payload.password)
        return UserRead(id=user.id, email=user.email)
    except IntegrityError as exc:
        await session.rollback()
        raise HTTPException(status_code=409, detail="Email already exists") from exc
