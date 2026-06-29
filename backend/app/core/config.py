import os
from dotenv import load_dotenv

# Load environment variables from the local .env file
load_dotenv()


class Settings:
    LIVEKIT_API_KEY = os.getenv("LIVEKIT_API_KEY")
    LIVEKIT_API_SECRET = os.getenv("LIVEKIT_API_SECRET")
    LIVEKIT_URL = os.getenv("LIVEKIT_URL")
    PUBLIC_LIVEKIT_URL = os.getenv("PUBLIC_LIVEKIT_URL", LIVEKIT_URL)

    # CORS Origins
    _frontend_urls = os.getenv("FRONTEND_URLS", "")
    BACKEND_CORS_ORIGINS = (
        [url.strip() for url in _frontend_urls.split(",")] if _frontend_urls else []
    )

    # Agent Name
    AGENT_NAME = os.getenv("AGENT_NAME", "confidence-agent")


settings = Settings()
