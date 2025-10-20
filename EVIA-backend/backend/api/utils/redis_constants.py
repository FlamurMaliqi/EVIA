"""
Redis key constants for the application.
These constants ensure consistent key naming across the application.
"""

def get_user_active_prompt_key(user_id: int) -> str:
    """Get the Redis key for storing the active system prompt for a specific user."""
    return f"active_system_prompt_user_{user_id}"

def get_user_active_prompt_id_key(user_id: int) -> str:
    """Get the Redis key for storing the active system prompt ID for a specific user."""
    return f"active_system_prompt_id_user_{user_id}"

def get_user_active_prompt_name_key(user_id: int) -> str:
    """Get the Redis key for storing the active system prompt name for a specific user."""
    return f"active_system_prompt_name_user_{user_id}"

def get_user_active_prompt_language_key(user_id: int) -> str:
    """Get the Redis key for storing the active system prompt language for a specific user."""
    return f"active_system_prompt_language_user_{user_id}"

# Legacy keys for backward compatibility (deprecated)
ACTIVE_SYSTEM_PROMPT_KEY = "active_system_prompt"
ACTIVE_SYSTEM_PROMPT_ID_KEY = "active_system_prompt_id"
ACTIVE_SYSTEM_PROMPT_NAME_KEY = "active_system_prompt_name"
ACTIVE_SYSTEM_PROMPT_LANGUAGE_KEY = "active_system_prompt_language" 