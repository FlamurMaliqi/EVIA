from typing import List, Optional
import logging
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import SQLModel

from ..models import SystemPrompt
from ..settings import REDIS_CLIENT, REDIS_URL
from ..utils.redis_constants import (
    get_user_active_prompt_key,
    get_user_active_prompt_id_key,
    get_user_active_prompt_name_key,
    get_user_active_prompt_language_key
)

logger = logging.getLogger(__name__)

class PromptService:
    def __init__(self, session: AsyncSession):
        self.session = session
        logger.info(f"Initializing PromptService with Redis URL: {REDIS_URL}")

    async def get_prompts(self, user_id: int) -> List[SystemPrompt]:
        """Get all system prompts for a specific user."""
        logger.info(f"Fetching all prompts for user {user_id} from database")
        try:
            result = await self.session.execute(
                select(SystemPrompt).where(SystemPrompt.user_id == user_id)
            )
            prompts = result.scalars().all()
            logger.info(f"Successfully retrieved {len(prompts)} prompts for user {user_id} from database")
            return prompts
        except Exception as e:
            logger.error(f"Error fetching prompts for user {user_id} from database: {e}")
            raise

    async def get_prompt(self, prompt_id: int, user_id: int) -> Optional[SystemPrompt]:
        """Get a specific system prompt by ID for a specific user."""
        logger.info(f"Fetching prompt {prompt_id} for user {user_id}")
        try:
            result = await self.session.execute(
                select(SystemPrompt).where(
                    SystemPrompt.id == prompt_id,
                    SystemPrompt.user_id == user_id
                )
            )
            prompt = result.scalar_one_or_none()
            if prompt:
                logger.info(f"Successfully retrieved prompt {prompt_id} for user {user_id}")
            else:
                logger.warning(f"Prompt {prompt_id} not found for user {user_id}")
            return prompt
        except Exception as e:
            logger.error(f"Error fetching prompt {prompt_id} for user {user_id}: {e}")
            raise

    async def create_prompt(self, prompt_data: dict, user_id: int) -> SystemPrompt:
        """Create a new system prompt for a specific user."""
        # If this prompt is being created as active, deactivate all others for this user first
        if prompt_data.get('is_active'):
            await self._deactivate_all_prompts_for_user(user_id)
            
        prompt = SystemPrompt(**prompt_data, user_id=user_id)
        self.session.add(prompt)
        await self.session.commit()
        await self.session.refresh(prompt)
        
        # If this is the first prompt or it's marked as active, update Redis
        if prompt.is_active:
            try:
                await self._update_active_prompt_in_redis(prompt)
            except Exception as e:
                logger.error(f"Error updating Redis for new prompt: {e}")
            
        return prompt

    async def update_prompt(self, prompt_id: int, prompt_data: dict, user_id: int) -> Optional[SystemPrompt]:
        """Update a system prompt for a specific user."""
        # Get the current prompt
        current_prompt = await self.get_prompt(prompt_id, user_id)
        if not current_prompt:
            return None

        # If this prompt is being activated, deactivate all others for this user first
        if prompt_data.get('is_active') and not current_prompt.is_active:
            await self._deactivate_all_prompts_for_user(user_id)

        # Update the prompt
        for key, value in prompt_data.items():
            setattr(current_prompt, key, value)
        
        await self.session.commit()
        await self.session.refresh(current_prompt)

        # If this prompt is being activated or deactivated, update Redis
        if 'is_active' in prompt_data:
            try:
                if current_prompt.is_active:
                    await self._update_active_prompt_in_redis(current_prompt)
                else:
                    await self._clear_active_prompt_from_redis(user_id)
            except Exception as e:
                logger.error(f"Error updating Redis for prompt {prompt_id}: {e}")
                
        return current_prompt

    async def delete_prompt(self, prompt_id: int, user_id: int) -> bool:
        """Delete a system prompt for a specific user."""
        prompt = await self.get_prompt(prompt_id, user_id)
        if not prompt:
            return False

        # If we're deleting the active prompt, clear Redis
        if prompt.is_active:
            try:
                await self._clear_active_prompt_from_redis(user_id)
            except Exception as e:
                logger.error(f"Error clearing Redis for deleted prompt {prompt_id}: {e}")
                # Don't fail the request if Redis clear fails

        await self.session.delete(prompt)
        await self.session.commit()
        return True

    async def _deactivate_all_prompts_for_user(self, user_id: int) -> None:
        """Deactivate all prompts for a specific user in the database."""
        stmt = update(SystemPrompt).where(SystemPrompt.user_id == user_id).values(is_active=False)
        await self.session.execute(stmt)
        await self.session.commit()

    async def _update_active_prompt_in_redis(self, prompt: SystemPrompt) -> None:
        """Update Redis with the active prompt information."""
        logger.info(f"Attempting to update Redis with active prompt {prompt.id}")
        try:
            # Test Redis connection
            await REDIS_CLIENT.ping()
            logger.info("Redis connection successful")
            
            # Then update Redis with the new active prompt
            await REDIS_CLIENT.set(get_user_active_prompt_key(prompt.user_id), prompt.content.encode('utf-8'))
            await REDIS_CLIENT.set(get_user_active_prompt_id_key(prompt.user_id), str(prompt.id).encode('utf-8'))
            await REDIS_CLIENT.set(get_user_active_prompt_name_key(prompt.user_id), prompt.name.encode('utf-8'))
            await REDIS_CLIENT.set(get_user_active_prompt_language_key(prompt.user_id), prompt.language.encode('utf-8'))
            logger.info(f"Successfully updated Redis with active prompt {prompt.id}")
        except Exception as e:
            logger.error(f"Error in _update_active_prompt_in_redis: {str(e)}")
            logger.error(f"Redis URL: {REDIS_URL}")
            raise

    async def _clear_active_prompt_from_redis(self, user_id: int) -> None:
        """Clear the active prompt from Redis for a specific user."""
        logger.info(f"Attempting to clear active prompt from Redis for user {user_id}")
        try:
            # Test Redis connection
            await REDIS_CLIENT.ping()
            logger.info("Redis connection successful")
            
            await REDIS_CLIENT.delete(get_user_active_prompt_key(user_id))
            await REDIS_CLIENT.delete(get_user_active_prompt_id_key(user_id))
            await REDIS_CLIENT.delete(get_user_active_prompt_name_key(user_id))
            await REDIS_CLIENT.delete(get_user_active_prompt_language_key(user_id))
            logger.info(f"Successfully cleared active prompt from Redis for user {user_id}")
        except Exception as e:
            logger.error(f"Error in _clear_active_prompt_from_redis for user {user_id}: {str(e)}")
            logger.error(f"Redis URL: {REDIS_URL}")
            raise 