# app/routers/chat.py
from typing import Annotated
from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from datetime import datetime

from ..models import BaseInteractionUser, Chat, Transcript
from ..dependencies import get_current_active_user, get_model, get_session

chat_router = APIRouter()


async def authorize_chat_access(
        chat_id: int,
        current_user: BaseInteractionUser,
        session: AsyncSession
) -> Chat:
    chat_model = await get_model(chat_id, Chat, session)
    if chat_model.user_id != current_user.id:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            "Unauthorized access"
        )
    return chat_model


@chat_router.post("/chat/", response_model=Chat)
async def create_chat(
        current_user: Annotated[BaseInteractionUser, Depends(get_current_active_user)],
        session: AsyncSession = Depends(get_session)
):
    chat_model = Chat(
        user_id=current_user.id,
        last_used_at=datetime.now()
    )
    session.add(chat_model)
    await session.commit()
    await session.refresh(chat_model)

    return chat_model


@chat_router.get("/chat/", response_model=list[Chat])
async def get_all_chats(
        current_user: Annotated[BaseInteractionUser, Depends(get_current_active_user)],
        session: AsyncSession = Depends(get_session),
        offset: int = 0,
        limit: Annotated[int, Query(le=100)] = 100
):
    return (
        await session.exec(
            select(Chat)
            .where(Chat.user_id == current_user.id)
            .order_by(Chat.last_used_at.desc().nullslast())
            .offset(offset)
            .limit(limit)
        )
    ).all()


@chat_router.get("/chat/{chat_id}/", response_model=Chat)
async def get_chat(
        chat_id: int,
        current_user: Annotated[BaseInteractionUser, Depends(get_current_active_user)],
        session: AsyncSession = Depends(get_session)
):
    return await authorize_chat_access(chat_id, current_user, session)


@chat_router.put("/chat/{chat_id}/update-last-used/", response_model=Chat)
async def update_chat_last_used(
        chat_id: int,
        current_user: Annotated[BaseInteractionUser, Depends(get_current_active_user)],
        session: AsyncSession = Depends(get_session)
):
    chat = await authorize_chat_access(chat_id, current_user, session)
    chat.last_used_at = datetime.now()
    session.add(chat)
    await session.commit()
    await session.refresh(chat)
    return chat


@chat_router.put("/chat/{chat_id}/update-name/", response_model=Chat)
async def update_chat_name(
        chat_id: int,
        name: str,
        current_user: Annotated[BaseInteractionUser, Depends(get_current_active_user)],
        session: AsyncSession = Depends(get_session)
):
    chat = await authorize_chat_access(chat_id, current_user, session)
    chat.name = name
    session.add(chat)
    await session.commit()
    await session.refresh(chat)
    return chat


@chat_router.get("/chat/{chat_id}/transcripts/", response_model=list[Transcript])
async def get_chat_transcripts(
    chat_id: int,
    current_user: Annotated[BaseInteractionUser, Depends(get_current_active_user)],
    session: AsyncSession = Depends(get_session)
):
    # First verify chat access
    chat = await authorize_chat_access(chat_id, current_user, session)
    
    # Get all transcripts for this chat, ordered by creation date
    transcripts = await session.exec(
        select(Transcript)
        .where(Transcript.chat_id == chat_id)
        .order_by(Transcript.created_at.desc())
    )
    
    return transcripts.all()

@chat_router.delete("/chat/{chat_id}/", response_model=Chat)
async def delete_chat(
        chat_id: int,
        current_user: Annotated[BaseInteractionUser, Depends(get_current_active_user)],
        session: AsyncSession = Depends(get_session)
):
    chat = await authorize_chat_access(chat_id, current_user, session)
    await session.delete(chat)
    await session.commit()
    return chat