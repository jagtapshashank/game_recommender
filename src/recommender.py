from typing import List, Optional
from src.schemas import UserPreferences, GameCandidate, Recommendation
from src.igbd_client import igdb_request

# IGDB Platform IDs
PLATFORM_MAP = {
    "pc": [6],
    "ps5": [167],
    "ps4": [48],
    "xbox": [49, 169],   # Xbox One + Series X|S
    "switch": [130],
    "mobile": [34, 39],  # Android + iOS
}

# IGDB Genres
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
    "horror": [19],  # theme but we reuse ID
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


def build_where_clause(prefs: UserPreferences) -> str:
    clauses = []

    if prefs.platform:
        ids = PLATFORM_MAP.get(prefs.platform)
        if ids:
            clauses.append(f"platforms = ({','.join(map(str, ids))})")

    if prefs.genre:
        ids = GENRE_MAP.get(prefs.genre)
        if ids:
            clauses.append(f"genres = ({','.join(map(str, ids))})")

    if prefs.game_mode:
        ids = GAME_MODE_MAP.get(prefs.game_mode)
        if ids:
            clauses.append(f"game_modes = ({','.join(map(str, ids))})")

    if prefs.theme:
        ids = THEME_MAP.get(prefs.theme)
        if ids:
            clauses.append(f"themes = ({','.join(map(str, ids))})")

    if prefs.min_rating:
        clauses.append(f"total_rating > {prefs.min_rating}")

    if not clauses:
        return ""

    return "where " + " & ".join(clauses) + ";"


def build_query(prefs: UserPreferences, keyword: str) -> str:
    where_clause = build_where_clause(prefs)

    return f"""
        fields name, summary, total_rating, platforms, genres, game_modes, themes, first_release_date, url;
        search "{keyword}";
        {where_clause}
        limit 10;
    """


def get_candidate_games(prefs: UserPreferences) -> List[GameCandidate]:
    keyword = prefs.tone or prefs.genre or "popular"
    query = build_query(prefs, keyword)

    data = igdb_request(query)
    candidates = []

    for item in data:
        name = item.get("name", "Unknown")
        url = item.get("url", "")
        rating = item.get("total_rating")
        summary = item.get("summary")

        # Extract year if available
        year = None
        ts = item.get("first_release_date")
        if ts:
            import datetime
            year = datetime.datetime.utcfromtimestamp(ts).year

        c = GameCandidate(
            title=name,
            platform=prefs.platform,
            genres=[str(g) for g in item.get("genres", [])],
            url=url,
            year=year,
            score=rating,
            summary=summary,
        )
        candidates.append(c)

    return candidates


def rank_and_explain(prefs: UserPreferences, candidates: List[GameCandidate]) -> List[Recommendation]:
    # Sort by score descending
    candidates.sort(key=lambda c: c.score or 0, reverse=True)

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
