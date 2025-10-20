from typing import Annotated
from starlette.websockets import WebSocketState # Import WebSocketState
from deepgram import LiveTranscriptionEvents, DeepgramClient, DeepgramClientOptions, LiveOptions
from fastapi import (
    WebSocket,
    WebSocketDisconnect,
    APIRouter,
    Depends,
    status,
    HTTPException,
    Request,
    Query,
    Cookie
)
from fastapi.responses import Response
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from datetime import datetime

from ..models import BaseInteractionUser, Chat, Transcript
from ..settings import GROQ_CLIENT, GROQ_MODEL, REDIS_CLIENT
from ..dependencies import get_current_active_user, get_model, get_session, get_current_user
from ..services import groq_service
from ..utils.redis_constants import ACTIVE_SYSTEM_PROMPT_LANGUAGE_KEY, get_user_active_prompt_language_key
import os
import dotenv
import json
from loguru import logger
import uuid
import numpy as np # Import numpy for array manipulation
import math # Import math for sqrt

dotenv.load_dotenv()

DEEPGRAM_API_KEY = os.getenv("DEEPGRAM_API_KEY")
if not DEEPGRAM_API_KEY:
    raise ValueError("DEEPGRAM_API_KEY not found in environment variables")

config: DeepgramClientOptions = DeepgramClientOptions(
    verbose=0, # Set to 1 for more verbose logging from the SDK
)
dg_client = DeepgramClient(DEEPGRAM_API_KEY, config)

websocket_router = APIRouter()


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


@websocket_router.websocket("/ws/transcribe")
async def websocket_transcribe_endpoint(
    websocket: WebSocket,
    chat_id: int = Query(...),
    token: str = Query(...),
    session: AsyncSession = Depends(get_session)
):
    # Verify token and get current user
    try:
        current_user = await get_current_user(token, session)
        if not current_user:
            await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
            return
    except Exception as e:
        logger.error(f"Token verification failed: {e}")
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    # Verify chat access
    try:
        chat = await authorize_chat_access(chat_id, current_user, session)
    except Exception as e:
        logger.error(f"Chat access verification failed: {e}")
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    await websocket.accept()
    logger.info("WebSocket connection established.")
    session_id = str(uuid.uuid4())
    logger.info(f"New WebSocket connection established with session_id: {session_id}")

    # Get the active prompt when connection is established
    await groq_service.sync_active_prompt_to_redis(session, current_user.id)
    logger.info("Successfully synced active prompt to Redis")

    # Get the active prompt's language
    prompt_language = await REDIS_CLIENT.get(get_user_active_prompt_language_key(current_user.id))
    logger.info(f"Retrieved language from Redis: {prompt_language}")
    language = prompt_language.decode('utf-8') if prompt_language else "en"
    logger.info(f"Using language for Deepgram: {language}")

    dg_connection = None  # Define dg_connection outside try block
    accumulated_transcript = "" # Initialize accumulated transcript
    def add_text_to_transcript(text):
        nonlocal accumulated_transcript
        if accumulated_transcript:
            accumulated_transcript += text + " "
        else:
            accumulated_transcript = text + " "
        logger.info(f"Updated accumulated transcript: {accumulated_transcript}")
    try:
        dg_connection = dg_client.listen.asynclive.v("1")

        async def onMessage(dg_connection, result, *args, **kwargs):
            logger.debug(f"RAW Deepgram Message: {result}") # Log the raw result object

            speaker = None
            transcript_text = None

            # Extract transcript text and speaker (use first word's speaker for the segment)
            if hasattr(result.channel, 'alternatives') and len(result.channel.alternatives) > 0:
                alternative = result.channel.alternatives[0]
                transcript_text = alternative.transcript
                if hasattr(alternative, 'words') and len(alternative.words) > 0:
                    # Take speaker from the first word of the alternative
                    first_word = alternative.words[0]
                    if hasattr(first_word, 'speaker'):
                         speaker = first_word.speaker

            if transcript_text is None:
                logger.debug("No transcript text found in Deepgram message.")
                return # Nothing to send

            # Prepare data payload
            payload_data = {
                "text": transcript_text,
                "speaker": speaker, # Will be None if not available
                "is_final": result.is_final
            }

            # Log based on finality
            if result.is_final:
                logger.info(f"Final segment (Speaker {speaker}): {transcript_text}")
                add_text_to_transcript(transcript_text) # Keep updating accumulated for suggestions
            else:
                logger.debug(f"Interim segment (Speaker {speaker}): {transcript_text}")

            # Send structured data to frontend
            if websocket.client_state == WebSocketState.CONNECTED:
                await websocket.send_json({
                    "type": "transcript_segment",
                    "data": payload_data
                })
            else:
                logger.warning(f"WebSocket closed before sending {('final' if result.is_final else 'interim')} transcript segment.")

        async def onError(dg_connection, error, *args, **kwargs):
            logger.error(f"RAW Deepgram Error: {error}") # Log the raw error object
            logger.error(f"Deepgram error: {error}")
            # Ensure WebSocket is still open before sending
            if websocket.client_state == WebSocketState.CONNECTED:
                await websocket.send_json({"type": "error", "data": f"Deepgram error: {str(error)}"}) # Send str representation
            else:
                logger.warning("WebSocket closed before sending Deepgram error.")

        async def onOpen(dg_connection, *args, **kwargs):
            logger.info("Deepgram connection opened.")

        async def onClose(dg_connection, *args, **kwargs):
            logger.info("Deepgram connection closed.")

        async def onSpeechStarted(dg_connection, *args, **kwargs):
            logger.info("Speech started detected.")

        async def onUtteranceEnd(dg_connection, *args, **kwargs):
            logger.info("Utterance end detected.")

        # Register the event handlers
        dg_connection.on(LiveTranscriptionEvents.Transcript, onMessage)
        dg_connection.on(LiveTranscriptionEvents.Error, onError)
        dg_connection.on(LiveTranscriptionEvents.Open, onOpen)
        dg_connection.on(LiveTranscriptionEvents.Close, onClose)
        dg_connection.on(LiveTranscriptionEvents.SpeechStarted, onSpeechStarted)
        dg_connection.on(LiveTranscriptionEvents.UtteranceEnd, onUtteranceEnd)

        # Configure Deepgram options
        options = LiveOptions(
            model="nova-2",
            language=language,  # Use the language we got earlier
            encoding="linear16", # Explicitly set encoding
            sample_rate=16000,    # Explicitly set sample rate
            smart_format=True,    # Re-enable
            interim_results=True, # Re-enable
            utterance_end_ms="1000",
            diarize=True, # Speaker Separation
        )
        logger.info(f"Attempting Deepgram connection with options: {options}")

        await dg_connection.start(options)
        logger.info("Deepgram connection started successfully.")

        # Main loop to process incoming messages from the client WebSocket
        while True:
            try:
                data = await websocket.receive() # Wait for any message type (bytes, text, dict)
                # logger.debug(f"Backend WS: Received raw message: {data}") # Optional: very verbose

                message_type = data.get("type") if isinstance(data, dict) else None

                # Handle client disconnect message explicitly
                if message_type == "websocket.disconnect":
                     logger.warning(f"WebSocket client initiated disconnect: Code={data.get('code')}")
                     break # Exit loop immediately on client disconnect message

                if isinstance(data, dict) and message_type == "websocket.receive":
                    # Handle dict data (FastAPI wraps text/bytes in dicts)
                    if data.get("bytes"):
                        audio_data = data["bytes"]
                        # rms_level = calculate_rms(audio_data) # Commented out
                        # logger.info(f"Backend WS: Received audio bytes (dict), length: {len(audio_data)}, RMS: {rms_level:.4f}") # Commented out
                        if dg_connection and dg_connection.is_connected():
                            # logger.debug(f"Backend WS: Sending {len(audio_data)} bytes to Deepgram.") # Commented out
                            await dg_connection.send(audio_data)
                    elif data.get("text"):
                        text_data = data["text"]
                        # logger.info(f"Backend WS: Received text command: {text_data}") # Can be noisy
                        # Process command JSON
                        try:
                            command_data = json.loads(text_data)
                            command = command_data.get('command')
                            if command == "suggest":
                                logger.info(f"Received suggest command for session {session_id}")
                                suggestion = await groq_service.get_suggestion(session_id, accumulated_transcript, current_user.id)
                                if websocket.client_state == WebSocketState.CONNECTED:
                                    await websocket.send_json({"type": "suggestion", "data": suggestion})
                                accumulated_transcript = "" # Optionally reset transcript after getting suggestion
                                logger.info(f"Suggestion sent for session {session_id}")
                            elif command == "reset":
                                logger.info(f"Received reset command for session {session_id}")
                                await groq_service.reset_context(session_id)
                                accumulated_transcript = "" # Reset accumulated transcript
                                if websocket.client_state == WebSocketState.CONNECTED:
                                    await websocket.send_json({"type": "status", "data": "Context reset"})
                                logger.info(f"Context reset for session {session_id}")
                            elif command == "history":
                                logger.info(f"Received history command for session {session_id}")
                                history = await groq_service.get_full_history(session_id)
                                if websocket.client_state == WebSocketState.CONNECTED:
                                    await websocket.send_json({"type": "history", "data": history})
                                logger.info(f"History sent for session {session_id}")
                            else:
                                logger.warning(f"Received unknown command: {command} for session {session_id}")
                        except json.JSONDecodeError:
                            logger.error(f"Failed to decode JSON command: {text_data}")
                            if websocket.client_state == WebSocketState.CONNECTED:
                                await websocket.send_json({"type": "error", "data": "Invalid JSON command"})
                        except Exception as e:
                            logger.exception(f"Error processing command for session {session_id}: {e}")
                            if websocket.client_state == WebSocketState.CONNECTED:
                                await websocket.send_json({"type": "error", "data": f"Error processing command: {str(e)}"})

                elif isinstance(data, bytes):
                    # Handle binary data directly (might come from non-FastAPI clients or specific JS setups)
                    audio_data = data
                    # rms_level = calculate_rms(audio_data) # Commented out
                    # logger.info(f"Backend WS: Received audio bytes directly, length: {len(audio_data)}, RMS: {rms_level:.4f}") # Commented out
                    if dg_connection and dg_connection.is_connected():
                        # logger.debug(f"Backend WS: Sending {len(audio_data)} bytes to Deepgram.") # Commented out
                        await dg_connection.send(audio_data)

                # Removed redundant string/command handling here, assume commands come via dict/text

                else:
                     # Log unexpected message types/formats if they occur
                     logger.warning(f"Backend WS: Received unhandled message format: {type(data)}, data: {data}")

            except WebSocketDisconnect as e:
                logger.warning(f"WebSocket disconnected during receive loop: Code={e.code} Reason='{e.reason}'")
                break # Exit the main processing loop cleanly

            except Exception as e:
                # Log other errors during receive/process loop
                logger.error(f"Error during WebSocket receive/process loop: {e}", exc_info=True)
                # Decide if we should break the loop or try to continue
                break # Example: break on any error in the loop

    except Exception as e:
        # Catch errors during initial setup (e.g., Deepgram start)
        logger.error(f"Error setting up WebSocket connection or Deepgram: {e}", exc_info=True)
        # Attempt to close the WebSocket gracefully if possible
        if websocket.client_state == WebSocketState.CONNECTED:
            try:
                await websocket.close(code=status.WS_1011_INTERNAL_ERROR, reason=f"Server setup error: {str(e)}")
            except Exception as close_exc:
                logger.error(f"Failed to close WebSocket after setup error: {close_exc}")

    finally:
        logger.info(f"Cleaning up WebSocket connection for session {session_id}.")
        
        # Save transcript if there's content
        if accumulated_transcript:
            try:
                transcript = Transcript(
                    chat_id=chat_id,
                    content=accumulated_transcript
                )
                session.add(transcript)
                await session.commit()
                logger.info(f"Transcript saved for chat {chat_id}")
            except Exception as e:
                logger.error(f"Failed to save transcript: {e}")

        # Safely attempt to finish Deepgram connection
        if dg_connection: # Check if dg_connection was initialized
            try:
                # Check connection status using the correct method
                # NOTE: Deepgram SDK v3+ likely uses a synchronous check or property
                if dg_connection.is_connected(): # Assuming sync check is correct based on prior logs/warnings
                    logger.info("Deepgram connection is active, attempting to finish.")
                    await dg_connection.finish()
                    logger.info("Deepgram connection finished.")
                else:
                    logger.info("Deepgram connection already closed or not started.")
            except AttributeError:
                 logger.warning("Deepgram connection object may not have 'is_connected' method or state changed.")
            except RuntimeError as rt_err:
                 # Catch potential errors if finish() is called on an improper state
                 logger.error(f"Runtime error during Deepgram finish (potentially already closing/closed): {rt_err}")
            except Exception as dg_finish_error:
                logger.error(f"Generic error during Deepgram finish: {dg_finish_error}", exc_info=True)

        # Ensure WebSocket is closed from the server side if the client didn't disconnect
        if websocket.client_state == WebSocketState.CONNECTED:
             try:
                 logger.info("WebSocket still connected in finally block, closing server-side.")
                 await websocket.close(code=status.WS_1001_GOING_AWAY)
             except Exception as ws_close_exc:
                 logger.error(f"Error closing WebSocket in finally block: {ws_close_exc}")
        else:
             logger.info(f"WebSocket already in state: {websocket.client_state}")


