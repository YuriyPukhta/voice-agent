from pydantic import BaseModel
from typing import List

class TokenRequest(BaseModel):
    username: str

class TokenResponse(BaseModel):
    token: str
    livekit_url: str
    room_name: str

class ParticipantResponse(BaseModel):
    identity: str
    name: str
    joined_at: int
