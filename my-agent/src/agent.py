import logging
import os
import asyncio

from dotenv import load_dotenv
from livekit import rtc
from livekit.agents import (
    AgentServer,
    AgentSession,
    JobContext,
    cli,
)
from livekit.plugins import deepgram, openai

from assistant import Assistant
from audio import setup_audio_monitoring
from handlers import setup_session_handlers

logger = logging.getLogger("agent")

load_dotenv(".env.local")

server = AgentServer()


@server.rtc_session(agent_name="my-agent")
async def my_agent(ctx: JobContext):
    ctx.log_context_fields = {
        "room": ctx.room.name,
    }
    
    logger.info("Initializing my-agent session...")

    # Set up raw audio stream subscription and peak volume monitoring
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
    @ctx.room.on("participant_connected")
    def on_participant_connected(participant: rtc.RemoteParticipant):
        name = participant.name or participant.identity
        logger.info(f"Participant connected: {name}. Updating assistant context...")
        asyncio.create_task(agent.update_user_name(name))

    @ctx.room.on("track_subscribed")
    def on_track_subscribed(track: rtc.Track, publication: rtc.RemoteTrackPublication, participant: rtc.RemoteParticipant):
        if track.kind == rtc.TrackKind.KIND_AUDIO:
            name = participant.name or participant.identity
            logger.info(f"Subscribed to audio track from {name}. Updating assistant context...")
            asyncio.create_task(agent.update_user_name(name))

    # Set up a voice AI pipeline using Deepgram (STT) and Kokoro TTS server (via OpenAI compatible endpoint)
    session = AgentSession(
        stt=deepgram.STTv2(),
        tts=openai.TTS(
            model="tts-1",
            voice="af_bella",
            base_url="http://localhost:8880/v1",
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
    cli.run_app(server)
