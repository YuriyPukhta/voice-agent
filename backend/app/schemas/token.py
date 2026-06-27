from pydantic import BaseModel
from typing import List

class TokenRequest(BaseModel):
    username: str
    room_name: str

class TokenResponse(BaseModel):
    token: str
    livekit_url: str

class ParticipantResponse(BaseModel):
    identity: str
    name: str
    joined_at: int
