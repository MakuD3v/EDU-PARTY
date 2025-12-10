from pydantic import BaseModel

class UserCreate(BaseModel):
    player_tag: str
    name: str

class UserResponse(BaseModel):
    id: int
    player_tag: str
    name: str

    class Config:
        from_attributes = True
