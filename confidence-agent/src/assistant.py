import logging
from typing import Optional

from livekit.agents import Agent, llm

from config import settings
from llm_provider import get_llm
from prompts import SYSTEM_PROMPT

logger = logging.getLogger("assistant")


class Assistant(Agent):
    def __init__(self, user_name: Optional[str] = None) -> None:
        self.user_name = user_name
        super().__init__(
            # Get the LLM from our provider (mocks if MOCK_LLM=true)
            llm=get_llm(),
            instructions=self._build_instructions(),
        )

    def _build_instructions(self) -> str:
        instructions = SYSTEM_PROMPT
        if self.user_name:
            instructions += f"\n\n# User Context\n\nThe user you are speaking to is named: {self.user_name}. Use their name occasionally to be friendly, but don't overdo it."
        return instructions

    async def update_user_name(self, name: str) -> None:
        if self.user_name != name:
            self.user_name = name
            logger.info(f"Updating assistant instructions with user name: {name}")
            await self.update_instructions(self._build_instructions())

    async def on_user_turn_completed(
        self, turn_ctx: llm.ChatContext, new_message: llm.ChatMessage
    ) -> None:
        """Called when the user has finished speaking, and the LLM is about to respond.
        Here we inject the transcription confidence score into the user message payload.
        """
        confidence = new_message.transcript_confidence
        debug_mode = settings.DEBUG_MODE
        if confidence is not None:
            if debug_mode:
                logger.info(
                    f"Adding STT confidence score to user message: {confidence:.2f}"
                )
            original_text = new_message.text_content or ""
            new_message.content = [
                f"{original_text}\n\n[STT Confidence Score: {confidence:.2f}]"
            ]

        if debug_mode:
            # Log the full chat history right before the LLM generates a response
            # We also explicitly mark interrupted assistant messages so the LLM is perfectly aware
            logger.info("=== CHAT HISTORY ===")
            for i, msg in enumerate(turn_ctx.messages()):
                text = getattr(msg, "text_content", "") or str(
                    getattr(msg, "content", "")
                )

                if msg.role == "assistant" and getattr(msg, "interrupted", False):
                    if not text.endswith("[Interrupted]"):
                        text += " ... [Interrupted]"
                        msg.content = text

                # Format nicely for the console, replacing newlines with spaces for single-line logging
                logger.info(
                    f"[{i}] {msg.role.upper()}: {text.strip().replace(chr(10), ' ')}"
                )
            logger.info("====================")
