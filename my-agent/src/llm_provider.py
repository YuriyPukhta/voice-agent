import os
import asyncio
from livekit.agents import llm
from livekit.plugins import openai
from livekit.agents.llm import LLM, LLMStream, ChatChunk, ChoiceDelta

class MockLLMStream(LLMStream):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    async def _run(self):
        await asyncio.sleep(0.5) # Simulate slight network delay
        chunk = ChatChunk(
            id="mock-id",
            delta=ChoiceDelta(content="Okey get your message", role="assistant")
        )
        self._event_ch.send_nowait(chunk)
        self._event_ch.close()

class MockLLM(LLM):
    def __init__(self):
        super().__init__()
        
    @property
    def model(self) -> str:
        return "mock-model"
        
    @property
    def provider(self) -> str:
        return "mock-provider"
        
    def chat(self, chat_ctx: llm.ChatContext, **kwargs) -> LLMStream:
        from livekit.agents import DEFAULT_API_CONNECT_OPTIONS
        return MockLLMStream(
            llm=self,
            chat_ctx=chat_ctx,
            tools=[],
            conn_options=DEFAULT_API_CONNECT_OPTIONS
        )

def get_llm() -> LLM:
    """
    Returns a MockLLM if MOCK_LLM=true in the environment,
    otherwise returns the real OpenAI LLM.
    """
    use_mock = os.getenv("MOCK_LLM", "false").lower() == "true"
    
    if use_mock:
        return MockLLM()
    else:
        # Replace with your actual real LLM model if needed (e.g. gpt-4o)
        model_name = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        return openai.LLM(model=model_name)
