from pydantic import BaseModel
from typing import List, Optional

class UserPreferences(BaseModel):
    # IGDB-filterable fields
    platform: Optional[str] = None      # pc, ps5, xbox, switch, mobile
    genre: Optional[str] = None         # action, rpg, puzzle, horror, etc.
    game_mode: Optional[str] = None     # singleplayer, multiplayer, coop
    theme: Optional[str] = None         # horror, fantasy, sci-fi, comedy
    min_rating: Optional[int] = None    # 50, 60, 70, 80, 90

    # Non-filter fields (still useful in final recommendation)
    tone: Optional[str] = None
    violence_ok: Optional[bool] = None
    session_length: Optional[str] = None
    extra_notes: Optional[str] = None


class GameCandidate(BaseModel):
    title: str
    platform: Optional[str]
    genres: List[str]
    url: str
    year: Optional[int]
    score: Optional[float]
    summary: Optional[str]


class Recommendation(BaseModel):
    game: GameCandidate
    reason: str
