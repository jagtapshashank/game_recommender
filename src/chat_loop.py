from src.schemas import UserPreferences, Recommendation
from src.recommender import get_candidate_games, rank_and_explain


def collect_preferences() -> UserPreferences:
    print("🎮 Let's find a great game for you!\n")

    platform = input("Platform (pc, ps5, xbox, switch, mobile): ").strip().lower()
    genre = input("Genre (action, rpg, puzzle, horror, strategy, etc.): ").strip().lower()
    game_mode = input("Game mode (singleplayer, multiplayer, coop, or skip): ").strip().lower() or None
    theme = input("Theme (horror, fantasy, sci-fi, comedy, or skip): ").strip().lower() or None

    rating_pref = input("Minimum rating (0, 60, 70, 80, 90 or skip): ").strip()
    min_rating = int(rating_pref) if rating_pref.isdigit() else None

    tone = input("Tone preference (story-rich, cozy, open-world, difficult, skip): ").strip().lower() or None
    session_length = input("Session length (short <30m, medium, long): ").strip().lower()
    violence = input("Violence / gore okay? (yes/no): ").strip().lower()
    extra_notes = input("Anything else? (optional): ").strip().lower() or None

    return UserPreferences(
        platform=platform or None,
        genre=genre or None,
        game_mode=game_mode or None,
        theme=theme or None,
        min_rating=min_rating or None,
        tone=tone or None,
        session_length=session_length or None,
        violence_ok=(violence == "yes"),
        extra_notes=extra_notes,
    )


def run_chat():
    prefs = collect_preferences()
    print("\n🔎 Searching IGDB for matching games...\n")

    candidates = get_candidate_games(prefs)

    if not candidates:
        print("❌ No results found. Try changing filters.")
        return

    recs: list[Recommendation] = rank_and_explain(prefs, candidates)

    print("🎮 Recommended Games:\n")
    for i, rec in enumerate(recs[:5], start=1):
        g = rec.game
        print(f"{i}. {g.title}")
        if g.year:
            print(f"   Year: {g.year}")
        if g.score:
            print(f"   Rating: {g.score:.1f}/100")
        if g.summary:
            print(f"   Summary: {g.summary[:200]}...")
        print(f"   Why: {rec.reason}")
        if g.url:
            print(f"   Link: {g.url}")
        print()


if __name__ == "__main__":
    run_chat()
