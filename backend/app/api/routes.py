import uuid
from fastapi import APIRouter, Depends
from typing import List
from app.schemas.token import TokenRequest, TokenResponse, ParticipantResponse
from app.services.livekit import LiveKitService
from app.core.config import settings

router = APIRouter()

@router.post("/token", response_model=TokenResponse)
async def get_token(request: TokenRequest, livekit_service: LiveKitService = Depends()):
    """
    Endpoint to fetch a LiveKit access token.
    """
    import re
    sanitized_user = re.sub(r'[^a-zA-Z0-9]', '-', request.username).lower()
    random_id = str(uuid.uuid4())[:6]
    generated_room_name = f"room-{sanitized_user}-{random_id}"

    token_str = livekit_service.generate_livekit_token(
        username=request.username, 
        room_name=generated_room_name
    )
    
    return TokenResponse(
        token=token_str,
        livekit_url=settings.PUBLIC_LIVEKIT_URL,
        room_name=generated_room_name
    )

@router.get("/participants/{room_name}", response_model=List[ParticipantResponse])
async def get_participants(room_name: str, livekit_service: LiveKitService = Depends()):
    """
    Endpoint to fetch active participants in a specific LiveKit room.
    """
    livekit_participants = await livekit_service.get_room_participants(room_name)
    
    # Map the livekit.protocol.models.ParticipantInfo to our ParticipantResponse schema
    # joined_at is usually a timestamp
    response_list = []
    # According to SDK: .participants is the list
    participants_list = livekit_participants.participants if hasattr(livekit_participants, 'participants') else livekit_participants
    
    for p in participants_list:
        response_list.append(
            ParticipantResponse(
                identity=p.identity,
                name=p.name,
                joined_at=p.joined_at
            )
        )
        
    return response_list

