


from pydantic import BaseModel, Field
from typing import List, Dict
from enum import Enum

class Level(str, Enum):
    easy = "easy"
    medium = "medium"
    hard = "hard"

class StartSessionRequest(BaseModel):
    display_name: str = Field(min_length=1, max_length=80)
    level: Level
    image_count: int = Field(3, ge=1, le=3)

class ImageOut(BaseModel):
    image_id: str
    image_url: str
    position: int

class StartSessionResponse(BaseModel):
    level_session_id: str
    level: Level
    image_count: int
    images: List[ImageOut]

class SubmitAllRequest(BaseModel):
    items: List[Dict[str, str]]  # [{ "image_id": "...", "user_prompt": "..." }]

class FinalResult(BaseModel):
    per_image_scores: List[Dict]
    total_score: float
    rank: int
    total_players: int

class LeaderboardRow(BaseModel):
    display_name: str
    total_score: float
    completed_at: str
    rank: int
