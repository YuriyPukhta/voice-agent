import logging
import os
import array
import asyncio

from dotenv import load_dotenv
from livekit import rtc
from livekit.agents import (
    AgentServer,
    AgentSession,
    JobContext,
    TurnHandlingOptions,
    cli,
    inference,
    room_io,
)
from livekit.plugins import deepgram, openai

from assistant import Assistant

logger = logging.getLogger("agent")

load_dotenv(".env.local")


server = AgentServer()


@server.rtc_session(agent_name="my-agent")
async def my_agent(ctx: JobContext):
    # Logging setup
    # Add any other context you want in all log entries here
    ctx.log_context_fields = {
        "room": ctx.room.name,
    }
    
    logger.info("Initializing my-agent session...")

    @ctx.room.on("track_subscribed")
    def on_track_subscribed(track: rtc.Track, publication: rtc.RemoteTrackPublication, participant: rtc.RemoteParticipant):
        if track.kind == rtc.TrackKind.KIND_AUDIO:
            audio_stream = rtc.AudioStream(track)
            logger.info(f"🎧 Subscribed to audio track from {participant.identity}! Monitoring for sound...")
            
            async def monitor_volume():
                async for event in audio_stream:
                    # Convert raw PCM bytes to an array of 16-bit integers
                    pcm_data = array.array('h', event.frame.data.tobytes())
                    if not pcm_data:
                        continue
                    
                    # Get peak amplitude (0 to 32767)
                    peak = max(abs(x) for x in pcm_data)
                    
                    # Log if it's noticeably loud (filtering out pure background static)
                    if peak > 15000:
                        logger.info(f"🎤 RAW AUDIO HEARD! Peak volume: {peak}/32767")
            asyncio.create_task(monitor_volume())

    from livekit.agents import stt
    # Set up a voice AI pipeline using OpenAI, Cartesia, Deepgram, and the LiveKit turn detector
    session = AgentSession(
        # Speech-to-text (STT) is your agent's ears, turning the user's speech into text that the LLM can understand
        # See all available models at https://docs.livekit.io/agents/models/stt/
        stt=deepgram.STTv2(),
        # Text-to-speech (TTS) is your agent's voice, turning the LLM's text into speech that the user can hear
        # Using local Kokoro TTS server via OpenAI compatible endpoint
        tts=openai.TTS(
            model="tts-1",
            voice="af_bella",
            base_url="http://localhost:8880/v1",
            api_key="not-needed",
            response_format="wav",
        ),
    )

    @session.on("user_state_changed")
    def on_user_state_changed(event):
        old_state = getattr(event, 'old_state', None)
        new_state = getattr(event, 'new_state', None)
        if old_state == "listening" and new_state == "speaking":
            logger.info("====== USER STARTED SPEAKING ======")
        elif old_state == "speaking" and new_state == "listening":
            logger.info("====== USER FINISHED SPEAKING ======")
            
            # Use VAD silence detection to push a fallback message to the LLM if STT was empty
            async def fallback_reply():
                await asyncio.sleep(1.0) # Wait 1 second to give STT time to trigger LLM
                if getattr(session, 'agent_state', None) == "listening":
                    logger.info("Silence detected but STT found no words. Passing empty text to LLM!")
                    
                    from livekit.agents import llm
                    msg = llm.ChatMessage(role="user", content=["TEXT: EMPTY CONFIDENSE: 00"])
                    # Emulate an STT confidence score of 0.0
                    setattr(msg, "transcript_confidence", 0.0)
                    
                    async def trigger_events():
                        # Fetch the active Assistant instance
                        assistant = getattr(session, '_agent', None)
                        # Manually trigger its turn completed event before appending
                        if assistant and hasattr(assistant, 'on_user_turn_completed'):
                            await assistant.on_user_turn_completed(session.history, msg)
                            
                        # Inject into context and trigger the internal LLM generation pipeline
                        session.history.insert(msg)
                        session.generate_reply()
                    
                    asyncio.create_task(trigger_events())
            
            asyncio.create_task(fallback_reply())

    @session.on("agent_state_changed")
    def on_agent_state_changed(event):
        logger.info(f"Agent state changed: {getattr(event, 'old_state', '')} -> {getattr(event, 'new_state', '')}")

    @session.on("user_input_transcribed")
    def on_user_input_transcribed(event):
        transcript = getattr(event, 'transcript', '')
        if getattr(event, "is_final", False):
            logger.info(f"User STT Transcript (Final): {transcript}")
        else:
            logger.info(f"User STT Transcript (Partial): {transcript}")

    @session.on("conversation_item_added")
    def on_conversation_item_added(event):
        item = getattr(event, "item", None)
        if item and getattr(item, "role", "") == "assistant":
            text = getattr(item, "text_content", "") or str(getattr(item, "content", ""))
            logger.info(f"Agent LLM generated response: {text}")

    # Start the session, which initializes the voice pipeline and warms up the models
    logger.info("Starting AgentSession (warming up models)...")
    await session.start(
        agent=Assistant(),
        room=ctx.room,
    )

    # Force the agent to speak immediately to test the TTS engine
    await session.say("Hello, I am online and ready to go.")

    # # Add a virtual avatar to the session, if desired
    # # For other providers, see https://docs.livekit.io/agents/models/avatar/
    # avatar = anam.AvatarSession(
    #     persona_config=anam.PersonaConfig(
    #         name="...",
    #         avatarId="...",  # See https://docs.livekit.io/agents/models/avatar/plugins/anam
    #     ),
    # )
    # # Start the avatar and wait for it to join
    # await avatar.start(session, room=ctx.room)

    # Join the room and connect to the user
    logger.info("Connecting agent to the LiveKit room...")
    await ctx.connect()
    logger.info("Agent successfully connected and is ready!")


if __name__ == "__main__":
    cli.run_app(server)
