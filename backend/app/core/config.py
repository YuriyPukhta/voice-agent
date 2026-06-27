import os
from dotenv import load_dotenv

# Load environment variables from the local .env file
load_dotenv()

class Settings:
    LIVEKIT_API_KEY = os.getenv("LIVEKIT_API_KEY")
    LIVEKIT_API_SECRET = os.getenv("LIVEKIT_API_SECRET")
    LIVEKIT_URL = os.getenv("LIVEKIT_URL", "ws://localhost:7880")
    
    # CORS Origins
    BACKEND_CORS_ORIGINS = ["*"]

settings = Settings()
