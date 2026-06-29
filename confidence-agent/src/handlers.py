import asyncio
import logging

from livekit.agents import AgentSession

logger = logging.getLogger("agent.handlers")


def setup_session_handlers(session: AgentSession) -> None:
    """Configures state and transcript event handlers on the AgentSession."""

    @session.on("user_state_changed")
    def on_user_state_changed(event):
        old_state = getattr(event, "old_state", None)
        new_state = getattr(event, "new_state", None)
        if old_state == "listening" and new_state == "speaking":
            logger.info("====== USER STARTED SPEAKING ======")
        elif old_state == "speaking" and new_state == "listening":
            logger.info("====== USER FINISHED SPEAKING ======")

            # Use VAD silence detection to push a fallback message to the LLM if STT was empty
            async def fallback_reply():
                await asyncio.sleep(
                    1.0
                )  # Wait 1 second to give STT time to trigger LLM
                if getattr(session, "agent_state", None) == "listening":
                    # Prevent infinite echo loops by checking if the last user message was also an empty fallback
                    last_msg = None
                    if hasattr(session, "history") and session.history.messages():
                        for m in reversed(session.history.messages()):
                            if m.role == "user":
                                last_msg = getattr(m, "text_content", "") or str(
                                    getattr(m, "content", "")
                                )
                                break

                    if last_msg and "EMPTY CONFIDENSE" in last_msg:
                        logger.info(
                            "Consecutive silence detected. Ignoring to prevent infinite echo loops."
                        )
                        return

                    logger.info(
                        "Silence detected but STT found no words. Passing empty text to LLM!"
                    )

                    # Pass a direct string to generate_reply so LiveKit correctly handles the context injection
                    session.generate_reply(
                        user_input="EMPTY CONFIDENSE: 0.00 - The user made a noise but no speech was recognized."
                    )

            asyncio.create_task(fallback_reply())

    @session.on("agent_state_changed")
    def on_agent_state_changed(event):
        logger.info(
            f"Agent state changed: {getattr(event, 'old_state', '')} -> {getattr(event, 'new_state', '')}"
        )

    @session.on("user_input_transcribed")
    def on_user_input_transcribed(event):
        transcript = getattr(event, "transcript", "")
        if getattr(event, "is_final", False):
            logger.info(f"User STT Transcript (Final): {transcript}")
        else:
            logger.info(f"User STT Transcript (Partial): {transcript}")

    @session.on("conversation_item_added")
    def on_conversation_item_added(event):
        item = getattr(event, "item", None)
        if item and getattr(item, "role", "") == "assistant":
            text = getattr(item, "text_content", "") or str(
                getattr(item, "content", "")
            )
            logger.info(f"Agent LLM generated response: {text}")


from livekit import rtc

from assistant import Assistant


def setup_room_handlers(room: rtc.Room, agent: Assistant) -> None:
    """Configures handlers for room events like participants joining or tracking subscriptions."""

    @room.on("participant_connected")
    def on_participant_connected(participant: rtc.RemoteParticipant):
        name = participant.name or participant.identity
        logger.info(f"Participant connected: {name}. Updating assistant context...")
        asyncio.create_task(agent.update_user_name(name))

    @room.on("track_subscribed")
    def on_track_subscribed(
        track: rtc.Track,
        publication: rtc.RemoteTrackPublication,
        participant: rtc.RemoteParticipant,
    ):
        if track.kind == rtc.TrackKind.KIND_AUDIO:
            name = participant.name or participant.identity
            logger.info(
                f"Subscribed to audio track from {name}. Updating assistant context..."
            )
            asyncio.create_task(agent.update_user_name(name))
