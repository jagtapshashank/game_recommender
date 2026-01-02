"""
Updated recommender that queries MongoDB instead of IGDB API directly.
This is much faster and doesn't require API calls for every search.
"""

import datetime
from typing import List, Optional
from src.schemas import UserPreferences, GameCandidate, Recommendation
from src.mongodb_client import get_db

# Same maps as before
PLATFORM_MAP = {
    "pc": [6],
    "ps5": [167],
    "ps4": [48],
    "xbox": [49, 169],
    "switch": [130],
    "mobile": [34, 39],
}

GENRE_MAP = {
    "action": [4],
    "adventure": [31],
    "rpg": [12],
    "shooter": [5],
    "strategy": [15],
    "simulation": [13],
    "sports": [14],
    "racing": [10],
    "puzzle": [9],
    "platformer": [8],
    "horror": [19],
    "indie": [32],
}

GAME_MODE_MAP = {
    "singleplayer": [1],
    "multiplayer": [2],
    "coop": [3],
}

THEME_MAP = {
    "horror": [19],
    "fantasy": [17],
    "sci-fi": [18],
    "comedy": [27],
}


def build_mongo_query(prefs: UserPreferences) -> dict:
    """Build MongoDB query from user preferences."""
    query = {}
    
    if prefs.platform:
        ids = PLATFORM_MAP.get(prefs.platform)
        if ids:
            query["platforms"] = {"$in": ids}
    
    if prefs.genre:
        ids = GENRE_MAP.get(prefs.genre)
        if ids:
            query["genres"] = {"$in": ids}
    
    if prefs.game_mode:
        ids = GAME_MODE_MAP.get(prefs.game_mode)
        if ids:
            query["game_modes"] = {"$in": ids}
    
    if prefs.theme:
        ids = THEME_MAP.get(prefs.theme)
        if ids:
            query["themes"] = {"$in": ids}
    
    if prefs.min_rating:
        query["total_rating"] = {"$gte": prefs.min_rating}
    
    return query


def get_candidate_games_from_db(prefs: UserPreferences, limit: int = 20) -> List[GameCandidate]:
    """
    Get game candidates from MongoDB database.
    Much faster than API calls!
    """
    db = get_db()
    games_collection = db.games
    
    # Build query
    query = build_mongo_query(prefs)
    
    # Add text search if tone/genre is specified
    search_term = prefs.tone or prefs.genre
    if search_term and not query.get("genres"):
        # Use regex search on name and summary
        query["$or"] = [
            {"name": {"$regex": search_term, "$options": "i"}},
            {"summary": {"$regex": search_term, "$options": "i"}}
        ]
    
    # Query MongoDB
    cursor = games_collection.find(query).sort("total_rating", -1).limit(limit)
    
    candidates = []
    for game in cursor:
        name = game.get("name", "Unknown")
        url = game.get("url", "")
        rating = game.get("total_rating")
        summary = game.get("summary")
        
        # Extract year if available
        year = None
        ts = game.get("first_release_date")
        if ts:
            year = datetime.datetime.utcfromtimestamp(ts).year
        
        c = GameCandidate(
            title=name,
            platform=prefs.platform,
            genres=[str(g) for g in game.get("genres", [])],
            url=url,
            year=year,
            score=rating,
            summary=summary,
        )
        candidates.append(c)
    
    return candidates


def rank_and_explain(prefs: UserPreferences, candidates: List[GameCandidate]) -> List[Recommendation]:
    """Same ranking logic as before."""
    # Already sorted by rating from MongoDB query
    
    recs = []
    for g in candidates:
        reason_parts = []
        
        if prefs.genre:
            reason_parts.append(f"matches your interest in {prefs.genre} games")
        
        if prefs.platform:
            reason_parts.append(f"is available for {prefs.platform}")
        
        if prefs.game_mode:
            reason_parts.append(f"supports {prefs.game_mode}")
        
        if prefs.theme:
            reason_parts.append(f"fits your {prefs.theme} theme preference")
        
        if prefs.tone:
            reason_parts.append(f"aligns with your preference for {prefs.tone} games")
        
        if not reason_parts:
            reason_parts.append("is a well-rated game enjoyed by many players")
        
        reason = f"{g.title} " + " and ".join(reason_parts) + "."
        
        recs.append(Recommendation(game=g, reason=reason))
    
    return recs


# Additional convenience functions for MongoDB-based queries

def search_games_by_name(name: str, limit: int = 10) -> List[GameCandidate]:
    """Search games by name."""
    db = get_db()
    games_collection = db.games
    
    cursor = games_collection.find(
        {"name": {"$regex": name, "$options": "i"}},
        limit=limit
    ).sort("total_rating", -1)
    
    candidates = []
    for game in cursor:
        year = None
        ts = game.get("first_release_date")
        if ts:
            year = datetime.datetime.utcfromtimestamp(ts).year
        
        c = GameCandidate(
            title=game.get("name", "Unknown"),
            platform=None,
            genres=[str(g) for g in game.get("genres", [])],
            url=game.get("url", ""),
            year=year,
            score=game.get("total_rating"),
            summary=game.get("summary"),
        )
        candidates.append(c)
    
    return candidates


def get_trending_games(platform: Optional[str] = None, limit: int = 10) -> List[GameCandidate]:
    """Get trending (highly rated + recent) games."""
    db = get_db()
    games_collection = db.games
    
    # Games from last 2 years with good ratings
    two_years_ago = int(datetime.datetime.now().timestamp()) - (2 * 365 * 24 * 60 * 60)
    
    query = {
        "total_rating": {"$gte": 75},
        "first_release_date": {"$gte": two_years_ago}
    }
    
    if platform:
        ids = PLATFORM_MAP.get(platform)
        if ids:
            query["platforms"] = {"$in": ids}
    
    cursor = games_collection.find(query).sort([
        ("total_rating", -1),
        ("first_release_date", -1)
    ]).limit(limit)
    
    candidates = []
    for game in cursor:
        year = None
        ts = game.get("first_release_date")
        if ts:
            year = datetime.datetime.utcfromtimestamp(ts).year
        
        c = GameCandidate(
            title=game.get("name", "Unknown"),
            platform=platform,
            genres=[str(g) for g in game.get("genres", [])],
            url=game.get("url", ""),
            year=year,
            score=game.get("total_rating"),
            summary=game.get("summary"),
        )
        candidates.append(c)
    
    return candidates