from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.schemas.auth import Token
from app.schemas.user import UserCreate, UserRead
from app.services.auth import create_access_token
from app.services.users import create_user, get_user_by_email, verify_password

router = APIRouter(prefix="/auth")


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def register(payload: UserCreate, session: AsyncSession = Depends(get_session)) -> UserRead:
    try:
        user = await create_user(session, email=str(payload.email), password=payload.password)
        return UserRead(id=user.id, email=user.email)
    except IntegrityError as exc:
        await session.rollback()
        raise HTTPException(status_code=409, detail="Email already exists") from exc


@router.post("/token", response_model=Token)
async def login(
    form: OAuth2PasswordRequestForm = Depends(),
    session: AsyncSession = Depends(get_session),
) -> Token:
    # OAuth2PasswordRequestForm даёт поля username/password (username = email)
    user = await get_user_by_email(session, form.username)
    if not user or not verify_password(form.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    token = create_access_token(user.id)
    return Token(access_token=token)
