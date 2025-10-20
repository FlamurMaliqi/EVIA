from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import SQLModel
import logging

from ..models import SystemPrompt, User
from ..dependencies import get_session, get_current_user
from ..services.prompt_service import PromptService

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

prompts_router = APIRouter()

class PromptCreate(SQLModel):
    name: str
    content: str
    description: str | None = None
    language: str = "en"
    is_active: bool = False

class PromptUpdate(SQLModel):
    name: str | None = None
    content: str | None = None
    description: str | None = None
    language: str | None = None
    is_active: bool | None = None

@prompts_router.get("/prompts", response_model=List[SystemPrompt])
async def list_prompts(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session)
):
    """
    List all system prompts for the current user. Accessible by all authenticated users.
    """
    logger.info(f"Received request to list prompts from user: {current_user.username}")
    try:
        service = PromptService(session)
        prompts = await service.get_prompts(current_user.id)
        logger.info(f"Successfully retrieved {len(prompts)} prompts")
        return prompts
    except Exception as e:
        logger.error(f"Error listing prompts: {str(e)}")
        raise

@prompts_router.get("/prompts/{prompt_id}", response_model=SystemPrompt)
async def get_prompt(
    prompt_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session)
):
    """
    Get a specific system prompt for the current user. Accessible by all authenticated users.
    """
    service = PromptService(session)
    prompt = await service.get_prompt(prompt_id, current_user.id)
    if not prompt:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Prompt not found"
        )
    return prompt

@prompts_router.post("/prompts", response_model=SystemPrompt)
async def create_prompt(
    prompt: PromptCreate,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session)
):
    """
    Create a new system prompt for the current user. Accessible by all authenticated users.
    """
    service = PromptService(session)
    try:
        return await service.create_prompt(prompt.model_dump(), current_user.id)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

@prompts_router.put("/prompts/{prompt_id}", response_model=SystemPrompt)
async def update_prompt(
    prompt_id: int,
    prompt_update: PromptUpdate,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session)
):
    """
    Update a system prompt for the current user. Accessible by all authenticated users.
    """
    service = PromptService(session)
    try:
        updated_prompt = await service.update_prompt(prompt_id, prompt_update.model_dump(exclude_unset=True), current_user.id)
        if not updated_prompt:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Prompt not found"
            )
        return updated_prompt
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

@prompts_router.delete("/prompts/{prompt_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_prompt(
    prompt_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session)
):
    """
    Delete a system prompt for the current user. Accessible by all authenticated users.
    """
    service = PromptService(session)
    try:
        if not await service.delete_prompt(prompt_id, current_user.id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Prompt not found"
            )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        ) 