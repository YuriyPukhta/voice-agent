import os

from dotenv import load_dotenv

# Load environment variables from the local .env file
load_dotenv(".env")


class Settings:
    MOCK_LLM = os.getenv("MOCK_LLM", "false").lower() == "true"
    OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    DEBUG_MODE = os.getenv("DEBUG_MODE", "false").lower() == "true"
    TTS_BASE_URL = os.getenv("TTS_BASE_URL", "http://localhost:8880/v1")
    ENABLE_AUDIO_MONITORING = (
        os.getenv("ENABLE_AUDIO_MONITORING", "true").lower() == "true"
    )
    AGENT_NAME = os.getenv("AGENT_NAME", "confidence-agent")


settings = Settings()
