import logging
import os
import asyncio

from dotenv import load_dotenv
from livekit import rtc
from livekit.agents import (
    WorkerOptions,
    AgentSession,
    JobContext,
    JobRequest,
    cli,
)
from livekit.plugins import deepgram, openai

from assistant import Assistant
from audio import setup_audio_monitoring
from handlers import setup_session_handlers, setup_room_handlers
from config import settings

logger = logging.getLogger("agent")

load_dotenv(".env")

async def request_handler(req: JobRequest) -> None:
    logger.info(f"Received job request for room {req.room.name}")
    await req.accept()


async def my_agent(ctx: JobContext):
    ctx.log_context_fields = {
        "room": ctx.room.name,
    }
    
    logger.info("Initializing confidence-agent session...")

    # Set up raw audio stream subscription and peak volume monitoring (if enabled)
    if settings.ENABLE_AUDIO_MONITORING:
        setup_audio_monitoring(ctx.room)


    # Join the room and connect to the user first so we can sync the room state
    logger.info("Connecting agent to the LiveKit room...")
    await ctx.connect()
    logger.info("Agent successfully connected and is ready!")

    # Get the user's name if they are already in the room
    user_name = None
    if ctx.room.remote_participants:
        p = next(iter(ctx.room.remote_participants.values()))
        user_name = p.name or p.identity
        logger.info(f"Initially detected remote participant: {user_name}")

    agent = Assistant(user_name=user_name)

    # Dynamically update the assistant's user name if a participant joins or publishes their track later
    setup_room_handlers(ctx.room, agent)

    # Set up a voice AI pipeline using Deepgram (STT) and Kokoro TTS server (via OpenAI compatible endpoint)
    session = AgentSession(
        stt=deepgram.STTv2(),
        tts=openai.TTS(
            model="tts-1",
            voice="af_bella",
            base_url=settings.TTS_BASE_URL,
            api_key="not-needed",
            response_format="wav",
        ),
        turn_handling={
            "interruption": {
                "mode": "vad"
            }
        }
    )

    # Set up event handlers and VAD silence detection fallback logic on the session
    setup_session_handlers(session)

    # Start the session, which initializes the voice pipeline and warms up the models
    logger.info(f"Starting AgentSession for user: {user_name} (warming up models)...")
    await session.start(
        agent=agent,
        room=ctx.room,
    )

    # Force the agent to speak immediately to test the TTS engine
    await session.say("Hello, I am online and ready to go.")


if __name__ == "__main__":
    cli.run_app(
        WorkerOptions(
            agent_name=os.getenv("AGENT_NAME", "confidence-agent"),
            entrypoint_fnc=my_agent,
            request_fnc=request_handler,
        )
    )
