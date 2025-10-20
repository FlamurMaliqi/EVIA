import logging
import json
from typing import Dict, List, Optional
from ..settings import GROQ_CLIENT, GROQ_MODEL, REDIS_CLIENT
import os
import groq
from groq.types.chat import ChatCompletion
from groq.types.chat.chat_completion import Choice
from ..models import User, SystemPrompt
from ..utils.redis_constants import (
    get_user_active_prompt_key,
    get_user_active_prompt_id_key,
    get_user_active_prompt_name_key,
    get_user_active_prompt_language_key
)
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)

SESSION_TTL = 2 * 60 * 60

# Default system prompt to use if no active prompt is found
DEFAULT_SYSTEM_PROMPT = """You are a helpful AI assistant that provides accurate and concise information. 
You should be friendly and professional in your responses. 
If you're unsure about something, it's better to say so rather than make assumptions."""

async def sync_active_prompt_to_redis(session: AsyncSession, user_id: int) -> bool:
    """
    Sync the active prompt from database to Redis for a specific user.
    Returns True if sync was successful, False otherwise.
    """
    print(f"\n=== Syncing Active Prompt to Redis for User {user_id} ===")
    try:
        # Query for active prompt in database for this user
        result = await session.execute(
            select(SystemPrompt).where(
                SystemPrompt.is_active == True,
                SystemPrompt.user_id == user_id
            )
        )
        active_prompt = result.scalar_one_or_none()
        
        if active_prompt:
            print(f"Found active prompt in database (ID: {active_prompt.id}) for user {user_id}, updating Redis...")
            # Update Redis with the active prompt for this user
            await REDIS_CLIENT.set(get_user_active_prompt_key(user_id), active_prompt.content.encode('utf-8'))
            await REDIS_CLIENT.set(get_user_active_prompt_id_key(user_id), str(active_prompt.id).encode('utf-8'))
            await REDIS_CLIENT.set(get_user_active_prompt_name_key(user_id), active_prompt.name.encode('utf-8'))
            await REDIS_CLIENT.set(get_user_active_prompt_language_key(user_id), active_prompt.language.encode('utf-8'))
            print(f"Successfully synced active prompt to Redis for user {user_id}")
            return True
        else:
            print(f"No active prompt found in database for user {user_id}")
            return False
    except Exception as e:
        print(f"Error syncing prompt to Redis for user {user_id}: {e}")
        return False

async def get_active_prompt(user_id: int) -> str:
    """Get the active system prompt from Redis, falling back to default if not found."""
    print("\n=== Getting Active Prompt ===")
    try:
        # Try to get the active prompt from Redis
        print("Attempting to fetch prompt from Redis...")
        prompt_content = await REDIS_CLIENT.get(get_user_active_prompt_key(user_id))
        if prompt_content:
            decoded_content = prompt_content.decode('utf-8')
            print(f"Successfully fetched active prompt from Redis: {decoded_content[:100]}...")
            return decoded_content
        else:
            print("No active prompt found in Redis")
    except Exception as e:
        print(f"Error fetching prompt from Redis: {e}")
    
    # Return default prompt if Redis is empty or there's an error
    print("Using default system prompt")
    return DEFAULT_SYSTEM_PROMPT

class GroqService:
    def __init__(self):
        self.client = groq.Groq(api_key=os.getenv("GROQ_API_KEY"))
        self.model = "mixtral-8x7b-32768"

def _get_redis_key(session_id: str) -> str:
    """Generates the Redis key for a given session ID."""
    return f"groq_history:{session_id}"

async def get_suggestion(session_id: str, latest_transcript: str, user_id: int) -> str:
    """
    Gets a suggestion from Groq based on the conversation history stored in Redis and latest transcript.

    Args:
        session_id: The unique identifier for the transcription session.
        latest_transcript: The full transcript text received up to this point.
        user_id: The ID of the user making the request.

    Returns:
        The suggestion from the LLM, or an error message.
    """
    redis_key = _get_redis_key(session_id)
    history = []

    try:
        # Get the active system prompt for this user
        system_prompt = await get_active_prompt(user_id)
        
        # Get the active prompt's language from Redis for this user
        prompt_language = await REDIS_CLIENT.get(get_user_active_prompt_language_key(user_id))
        language = prompt_language.decode('utf-8') if prompt_language else "en"

        # Add language instruction to system prompt
        language_instruction = f"Please provide suggestions in {language} language."
        system_prompt = f"{system_prompt}\n{language_instruction}"
        
        # Fetch history from Redis
        history_json = await REDIS_CLIENT.get(redis_key)
        if history_json:
            history = json.loads(history_json)
            logger.debug(f"Retrieved history for session {session_id} from Redis.")
        else:
            # Initialize history with system prompt if not found
            logger.debug(f"Initializing new history for session {session_id} in Redis.")
            history = [{"role": "system", "content": system_prompt}]

        # Replace the last user message with the full updated transcript or add if new.
        if len(history) > 1 and history[-1]["role"] == "user":
            history[-1]["content"] = latest_transcript
        elif latest_transcript: # Only add user message if transcript is not empty
             history.append({"role": "user", "content": latest_transcript})

        # Prune history if only system prompt exists (no user input yet)
        messages_to_send = [msg for msg in history if msg["role"] != "user" or msg["content"]]
        if len(messages_to_send) <= 1: # Only system prompt exists, or user message is empty
            logger.info(f"Not sending to Groq for session {session_id}: Insufficient history.")
            # Store the initialized/updated history back to Redis even if we don't call Groq
            await REDIS_CLIENT.set(redis_key, json.dumps(history), ex=SESSION_TTL)
            return "Waiting for more conversation context..."

        # --- Call Groq API ---
        logger.debug(f"Sending to Groq for session {session_id}: History Length={len(messages_to_send)}")
        chat_completion = await GROQ_CLIENT.chat.completions.create(
            messages=messages_to_send,
            model=GROQ_MODEL,
            temperature=0.2,
            # Optional parameters remain the same
        )
        suggestion = chat_completion.choices[0].message.content

        # Add assistant's response to history
        if suggestion:
             history.append({"role": "assistant", "content": suggestion})
        logger.debug(f"Groq response for session {session_id}: {suggestion[:50]}...")

        # Store updated history back to Redis with TTL
        await REDIS_CLIENT.set(redis_key, json.dumps(history), ex=SESSION_TTL)

        return suggestion or "No suggestion generated."

    except json.JSONDecodeError as e:
        logger.error(f"Redis JSON decode error for session {session_id}: {e}", exc_info=True)
        # Attempt to delete potentially corrupted key
        await REDIS_CLIENT.delete(redis_key)
        return "Error: Could not load conversation history."
    except Exception as e:
        logger.error(f"Groq/Redis error for session {session_id}: {e}", exc_info=True)
        # Don't store history if API call failed, but maybe refresh TTL?
        # Optionally: await REDIS_CLIENT.expire(redis_key, SESSION_TTL)
        return f"Error generating suggestion: {e}"

async def reset_context(session_id: str):
    """Removes the conversation history for a given session ID from Redis."""
    redis_key = _get_redis_key(session_id)
    deleted_count = await REDIS_CLIENT.delete(redis_key)
    if deleted_count > 0:
        logger.info(f"Groq context reset for session {session_id} in Redis.")
    else:
        logger.warning(f"Attempted to reset context for non-existent session {session_id} in Redis.")

async def get_full_history(session_id: str) -> List[Dict[str, str]]:
    """Returns the full conversation history for a session ID from Redis."""
    redis_key = _get_redis_key(session_id)
    history = []
    try:
        history_json = await REDIS_CLIENT.get(redis_key)
        if history_json:
            history = json.loads(history_json)
    except json.JSONDecodeError as e:
        logger.error(f"Redis JSON decode error fetching history for session {session_id}: {e}", exc_info=True)
    except Exception as e:
         logger.error(f"Redis error fetching history for session {session_id}: {e}", exc_info=True)
    return history 