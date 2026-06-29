from fastapi import HTTPException
from livekit.api import AccessToken, VideoGrants, RoomConfiguration, RoomAgentDispatch
from app.core.config import settings
from livekit.api import LiveKitAPI

class LiveKitService:
    def __init__(self):
        if not settings.LIVEKIT_API_KEY or not settings.LIVEKIT_API_SECRET:
            raise HTTPException(
                status_code=500, 
                detail="LiveKit API Key or Secret not found in environment."
            )
        self.api_key = settings.LIVEKIT_API_KEY
        self.api_secret = settings.LIVEKIT_API_SECRET
        self.url = settings.LIVEKIT_URL

    def generate_livekit_token(self, username: str, room_name: str) -> str:
        """Generate a JWT for connecting to LiveKit."""
        grant = VideoGrants(
            room_join=True, 
            room=room_name,
            can_publish_sources=["microphone"] # Strictly enforce audio-only
        )
        
        access_token = AccessToken(
            self.api_key,
            self.api_secret
        )
        access_token.with_identity(username)
        access_token.with_name(username)
        access_token.with_grants(grant)
        
        # Automatically dispatch our agent to this room when the user joins
        access_token.with_room_config(RoomConfiguration(
            agents=[RoomAgentDispatch(agent_name=settings.AGENT_NAME)]
        ))
        
        return access_token.to_jwt()

    async def get_room_participants(self, room_name: str):
        """Fetch the list of participants currently in a LiveKit room."""
        # Initialize the API client
        api = LiveKitAPI(
            self.url,
            self.api_key,
            self.api_secret
        )

        try:
            # Fetch participants for the room
            from livekit.api import ListParticipantsRequest
            req = ListParticipantsRequest(room=room_name)
            participants = await api.room.list_participants(req)
            return participants
        except Exception as e:
            # If room doesn't exist, it throws an error. We can just return an empty list.
            print(f"Error fetching participants: {e}")
            return []
        finally:
            await api.aclose()
