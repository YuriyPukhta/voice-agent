from pydantic import BaseModel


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
