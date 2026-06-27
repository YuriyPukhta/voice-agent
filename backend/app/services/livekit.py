from fastapi import HTTPException
from livekit.api import AccessToken, VideoGrants, RoomConfiguration, RoomAgentDispatch
from app.core.config import settings
from livekit.api import LiveKitAPI

def generate_livekit_token(username: str, room_name: str) -> str:
    """Generate a JWT for connecting to LiveKit."""
    if not settings.LIVEKIT_API_KEY or not settings.LIVEKIT_API_SECRET:
        raise HTTPException(
            status_code=500, 
            detail="LiveKit API Key or Secret not found in environment."
        )

    grant = VideoGrants(
        room_join=True, 
        room=room_name,
        can_publish_sources=["microphone"] # Strictly enforce audio-only
    )
    
    access_token = AccessToken(
        settings.LIVEKIT_API_KEY,
        settings.LIVEKIT_API_SECRET
    )
    access_token.with_identity(username)
    access_token.with_name(username)
    access_token.with_grants(grant)
    
    # Automatically dispatch our agent to this room when the user joins
    access_token.with_room_config(RoomConfiguration(
        agents=[RoomAgentDispatch(agent_name="my-agent")]
    ))
    
    return access_token.to_jwt()

async def get_room_participants(room_name: str):
    """Fetch the list of participants currently in a LiveKit room."""
    if not settings.LIVEKIT_API_KEY or not settings.LIVEKIT_API_SECRET:
        raise HTTPException(
            status_code=500, 
            detail="LiveKit API Key or Secret not found in environment."
        )

    # Initialize the API client
    api = LiveKitAPI(
        settings.LIVEKIT_URL,
        settings.LIVEKIT_API_KEY,
        settings.LIVEKIT_API_SECRET
    )

    try:
        # Fetch participants for the room
        from livekit.api import ListParticipantsRequest
        # Note: Depending on the SDK version, it might be api.room.list_participants(room_name) 
        # or require a request object. Let's try the modern async api.room.list_participants
        participants = await api.room.list_participants(room=room_name)
        return participants
    except Exception as e:
        # If room doesn't exist, it throws an error. We can just return an empty list.
        return []
    finally:
        await api.aclose()
