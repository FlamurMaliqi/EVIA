from functools import lru_cache
from typing import AsyncGenerator, Annotated

from fastapi import HTTPException, status, Depends
from sqlmodel import SQLModel, select
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.ext.asyncio.engine import AsyncEngine

import jwt
from jwt.exceptions import InvalidTokenError

from .settings import (
    OAUTH2_SCHEME,
    SECRET_KEY,
    ALGORITHM,
    PWD_CONTEXT,
    DATABASE_URL
)
from .models import (
    TokenData,
    BaseInteractionUser,
    User
)


@lru_cache
def get_engine():
    return create_async_engine(DATABASE_URL, echo=True, future=True)


async def get_session(
        engine: Annotated[AsyncEngine, Depends(get_engine)]
) -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSession(engine) as session:
        yield session


async def get_model(
        model_id: int,
        model: SQLModel,
        session: AsyncSession
) -> SQLModel:
    db_model = await session.get(model, model_id)
    if not db_model:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            f"{model.__name__} not found"
        )
    return db_model


def verify_password(plain_password, hashed_password):
    return PWD_CONTEXT.verify(plain_password, hashed_password)


def get_password_hash(password: str):
    return PWD_CONTEXT.hash(password)


async def get_user(username: str, session: AsyncSession):
    result = await session.exec(select(User).where(User.username == username))
    user = result.one_or_none()

    if user:
        return user


async def authenticate_user(
        username: str, password: str,
        session: AsyncSession = Depends(get_session)
):
    user = await get_user(username, session)
    if not user:
        return False
    if not verify_password(password, user.hashed_password):
        return False
    return user


async def get_current_user(
        token: Annotated[str, Depends(OAUTH2_SCHEME)],
        session: AsyncSession = Depends(get_session)
):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = TokenData(username=username)
    except InvalidTokenError:
        raise credentials_exception
    user = await get_user(username=token_data.username, session=session)
    if user is None:
        raise credentials_exception
    return user


async def get_current_active_user(
    current_user: Annotated[BaseInteractionUser, Depends(get_current_user)],
):
    if current_user.disabled:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user


async def get_current_admin_user(
    current_user: Annotated[BaseInteractionUser, Depends(get_current_active_user)],
):
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    return current_user
