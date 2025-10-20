from datetime import datetime, timedelta, timezone
from typing import Annotated, List

from fastapi import Depends, HTTPException, status, APIRouter
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlalchemy.exc import IntegrityError
from sqlalchemy import select
from pydantic import BaseModel

import jwt

from ..dependencies import (
    get_session, authenticate_user, get_password_hash,
    get_current_active_user
)
from ..models import BaseInteractionUser, User, Token, UserCreate, UserAuthenticate
from ..settings import SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES


class UserListResponse(BaseModel):
    users: List[BaseInteractionUser]


class AdminStatusUpdate(BaseModel):
    is_admin: bool


class UserCreateWithConsent(UserCreate):
    data_retention_accepted: bool


authentication_router = APIRouter()


async def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


@authentication_router.post("/login/")
async def login_for_access_token(
        login_data: UserAuthenticate,
        session: AsyncSession = Depends(get_session),
) -> Token:
    user = await authenticate_user(login_data.username, login_data.password, session)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = await create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    access_token = Token(access_token=access_token, token_type="bearer")
    session.add(access_token)
    await session.commit()
    await session.refresh(access_token)
    return access_token


@authentication_router.post("/signup/", response_model=BaseInteractionUser)
async def create_user(
        user: UserCreateWithConsent,
        session: AsyncSession = Depends(get_session),
):
    # Check if email already exists
    existing_user = await session.exec(select(User).where(User.email == user.email))
    if existing_user.first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email address already in use",
        )

    try:
        hashed_password = get_password_hash(user.password)
        user_data = user.model_dump()
        user_data.pop('password')  # Remove password from data before creating user
        user = User(
            **user_data,
            hashed_password=hashed_password
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)

    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already exists",
        )

    return user


@authentication_router.get("/users/me/", response_model=BaseInteractionUser)
async def get_current_user(
        current_user: Annotated[BaseInteractionUser, Depends(get_current_active_user)],
):
    return current_user






