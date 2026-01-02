"""
Interactive CLI for game recommendations using MongoDB.
Much faster than API calls!
"""

from src.schemas import UserPreferences, Recommendation
from src.mongodb_recommender import (
    get_candidate_games_from_db,
    rank_and_explain,
    search_games_by_name,
    get_trending_games
)
from src.mongodb_client import get_db, close_connection
import datetime


def print_banner():
    """Print welcome banner."""
    print("\n" + "="*70)
    print("🎮 GAME RECOMMENDER SYSTEM")
    print("="*70)
    print("Powered by MongoDB | 346,715+ Games Available")
    print("="*70 + "\n")


def print_menu():
    """Print main menu options."""
    print("\n" + "─"*70)
    print("What would you like to do?")
    print("─"*70)
    print("1. 🔍 Search for a game by name")
    print("2. 🎯 Get personalized recommendations")
    print("3. 🔥 View trending games")
    print("4. 📊 Browse by genre")
    print("5. 🎮 Browse by platform")
    print("6. ⭐ View top rated games")
    print("7. 📈 Database statistics")
    print("8. 🚪 Exit")
    print("─"*70)


def search_by_name():
    """Search for games by name."""
    print("\n🔍 Search Games")
    print("─"*70)
    
    search_term = input("Enter game name (or part of it): ").strip()
    
    if not search_term:
        print("❌ Search term cannot be empty!")
        return
    
    print(f"\n🔎 Searching for '{search_term}'...")
    
    games = search_games_by_name(search_term, limit=10)
    
    if not games:
        print(f"❌ No games found matching '{search_term}'")
        return
    
    print(f"\n✅ Found {len(games)} game(s):\n")
    
    for i, game in enumerate(games, 1):
        print(f"{i}. {game.title}")
        if game.year:
            print(f"   Year: {game.year}")
        if game.score:
            print(f"   Rating: {game.score:.1f}/100")
        if game.summary:
            summary = game.summary[:150] + "..." if len(game.summary) > 150 else game.summary
            print(f"   Summary: {summary}")
        if game.url:
            print(f"   Link: {game.url}")
        print()


def get_personalized_recommendations():
    """Get personalized game recommendations."""
    print("\n🎯 Personalized Recommendations")
    print("─"*70)
    print("Answer a few questions to get tailored recommendations:")
    print()
    
    # Platform
    print("Available platforms:")
    print("  pc, ps5, ps4, xbox, switch, mobile")
    platform = input("Platform (or press Enter to skip): ").strip().lower() or None
    
    # Genre
    print("\nAvailable genres:")
    print("  action, adventure, rpg, shooter, strategy, simulation,")
    print("  sports, racing, puzzle, platformer, horror, indie")
    genre = input("Genre (or press Enter to skip): ").strip().lower() or None
    
    # Game mode
    print("\nGame modes:")
    print("  singleplayer, multiplayer, coop")
    game_mode = input("Game mode (or press Enter to skip): ").strip().lower() or None
    
    # Theme
    print("\nThemes:")
    print("  horror, fantasy, sci-fi, comedy")
    theme = input("Theme (or press Enter to skip): ").strip().lower() or None
    
    # Minimum rating
    rating_input = input("\nMinimum rating (0-100, or press Enter to skip): ").strip()
    min_rating = None
    if rating_input.isdigit():
        min_rating = int(rating_input)
        if min_rating < 0 or min_rating > 100:
            print("⚠️  Rating must be between 0 and 100. Using default.")
            min_rating = None
    
    # Additional preferences
    tone = input("\nTone preference (story-rich, cozy, open-world, difficult, or skip): ").strip().lower() or None
    
    # Create preferences
    prefs = UserPreferences(
        platform=platform,
        genre=genre,
        game_mode=game_mode,
        theme=theme,
        min_rating=min_rating,
        tone=tone
    )
    
    print("\n🔎 Finding games that match your preferences...\n")
    
    candidates = get_candidate_games_from_db(prefs, limit=15)
    
    if not candidates:
        print("❌ No games found matching your criteria.")
        print("💡 Try adjusting your filters (fewer filters = more results)")
        return
    
    recs = rank_and_explain(prefs, candidates)
    
    print(f"✅ Found {len(recs)} recommendation(s):\n")
    print("─"*70)
    
    for i, rec in enumerate(recs[:10], start=1):
        g = rec.game
        print(f"\n{i}. {g.title}")
        if g.year:
            print(f"   📅 Year: {g.year}")
        if g.score:
            print(f"   ⭐ Rating: {g.score:.1f}/100")
        if g.summary:
            summary = g.summary[:200] + "..." if len(g.summary) > 200 else g.summary
            print(f"   📝 {summary}")
        print(f"   💭 Why: {rec.reason}")
        if g.url:
            print(f"   🔗 {g.url}")
    
    print("\n" + "─"*70)


def view_trending_games():
    """View trending games."""
    print("\n🔥 Trending Games")
    print("─"*70)
    
    print("Select platform (or press Enter for all platforms):")
    print("  pc, ps5, ps4, xbox, switch")
    platform = input("Platform: ").strip().lower() or None
    
    print("\n⏳ Fetching trending games...\n")
    
    games = get_trending_games(platform=platform, limit=15)
    
    if not games:
        print("❌ No trending games found for this platform.")
        return
    
    title = f"🔥 Trending Games" + (f" on {platform.upper()}" if platform else " (All Platforms)")
    print(f"{title}")
    print("─"*70)
    
    for i, game in enumerate(games, 1):
        print(f"\n{i}. {game.title}")
        if game.year:
            print(f"   Year: {game.year}")
        if game.score:
            print(f"   Rating: {game.score:.1f}/100")
        if game.summary:
            summary = game.summary[:150] + "..." if len(game.summary) > 150 else game.summary
            print(f"   {summary}")


def browse_by_genre():
    """Browse games by genre."""
    print("\n📊 Browse by Genre")
    print("─"*70)
    
    genres = {
        "1": ("action", "Action"),
        "2": ("adventure", "Adventure"),
        "3": ("rpg", "RPG"),
        "4": ("shooter", "Shooter"),
        "5": ("strategy", "Strategy"),
        "6": ("simulation", "Simulation"),
        "7": ("sports", "Sports"),
        "8": ("puzzle", "Puzzle"),
        "9": ("indie", "Indie"),
        "10": ("horror", "Horror")
    }
    
    for key, (_, name) in genres.items():
        print(f"{key}. {name}")
    
    choice = input("\nSelect genre (1-10): ").strip()
    
    if choice not in genres:
        print("❌ Invalid choice!")
        return
    
    genre_key, genre_name = genres[choice]
    
    rating_input = input("Minimum rating (0-100, or press Enter for any): ").strip()
    min_rating = int(rating_input) if rating_input.isdigit() else None
    
    prefs = UserPreferences(
        genre=genre_key,
        min_rating=min_rating
    )
    
    print(f"\n🔎 Finding top {genre_name} games...\n")
    
    games = get_candidate_games_from_db(prefs, limit=15)
    
    if not games:
        print(f"❌ No {genre_name} games found with these criteria.")
        return
    
    print(f"✅ Top {genre_name} Games:")
    print("─"*70 + "\n")
    
    for i, game in enumerate(games, 1):
        print(f"{i}. {game.title}")
        if game.score:
            print(f"   Rating: {game.score:.1f}/100")
        if game.year:
            print(f"   Year: {game.year}")
        print()


def browse_by_platform():
    """Browse games by platform."""
    print("\n🎮 Browse by Platform")
    print("─"*70)
    
    platforms = {
        "1": ("pc", "PC"),
        "2": ("ps5", "PlayStation 5"),
        "3": ("ps4", "PlayStation 4"),
        "4": ("xbox", "Xbox Series X|S / One"),
        "5": ("switch", "Nintendo Switch"),
        "6": ("mobile", "Mobile (iOS/Android)")
    }
    
    for key, (_, name) in platforms.items():
        print(f"{key}. {name}")
    
    choice = input("\nSelect platform (1-6): ").strip()
    
    if choice not in platforms:
        print("❌ Invalid choice!")
        return
    
    platform_key, platform_name = platforms[choice]
    
    rating_input = input("Minimum rating (0-100, or press Enter for any): ").strip()
    min_rating = int(rating_input) if rating_input.isdigit() else None
    
    prefs = UserPreferences(
        platform=platform_key,
        min_rating=min_rating
    )
    
    print(f"\n🔎 Finding top {platform_name} games...\n")
    
    games = get_candidate_games_from_db(prefs, limit=15)
    
    if not games:
        print(f"❌ No {platform_name} games found with these criteria.")
        return
    
    print(f"✅ Top {platform_name} Games:")
    print("─"*70 + "\n")
    
    for i, game in enumerate(games, 1):
        print(f"{i}. {game.title}")
        if game.score:
            print(f"   Rating: {game.score:.1f}/100")
        if game.year:
            print(f"   Year: {game.year}")
        print()


def view_top_rated():
    """View top rated games overall."""
    print("\n⭐ Top Rated Games")
    print("─"*70)
    
    min_rating_input = input("Minimum rating (default 90): ").strip()
    min_rating = int(min_rating_input) if min_rating_input.isdigit() else 90
    
    prefs = UserPreferences(min_rating=min_rating)
    
    print(f"\n🔎 Finding games rated {min_rating}+/100...\n")
    
    games = get_candidate_games_from_db(prefs, limit=20)
    
    if not games:
        print(f"❌ No games found with rating >= {min_rating}")
        return
    
    print(f"✅ Games rated {min_rating}+/100:")
    print("─"*70 + "\n")
    
    for i, game in enumerate(games, 1):
        print(f"{i}. {game.title} - {game.score:.1f}/100")
        if game.year:
            print(f"   Year: {game.year}")
        if game.summary:
            summary = game.summary[:120] + "..." if len(game.summary) > 120 else game.summary
            print(f"   {summary}")
        print()


def show_statistics():
    """Show database statistics."""
    db = get_db()
    
    print("\n📈 Database Statistics")
    print("="*70)
    
    total = db.games.count_documents({})
    with_ratings = db.games.count_documents({"total_rating": {"$exists": True, "$ne": None}})
    
    print(f"Total games: {total:,}")
    print(f"Games with ratings: {with_ratings:,}")
    print(f"Games without ratings: {(total - with_ratings):,}")
    
    # Average rating
    pipeline = [
        {"$match": {"total_rating": {"$exists": True, "$ne": None}}},
        {"$group": {"_id": None, "avg": {"$avg": "$total_rating"}}}
    ]
    result = list(db.games.aggregate(pipeline))
    if result:
        print(f"Average rating: {result[0]['avg']:.2f}/100")
    
    # Top platforms
    print("\n🎮 Top 5 Platforms:")
    pipeline = [
        {"$unwind": "$platforms"},
        {"$group": {"_id": "$platforms", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
        {"$limit": 5}
    ]
    
    platform_names = {6: "PC", 48: "PS4", 49: "Xbox One", 130: "Switch", 
                     167: "PS5", 169: "Xbox Series X|S", 14: "Mac",
                     3: "Linux", 39: "iOS", 34: "Android"}
    
    for doc in db.games.aggregate(pipeline):
        platform_name = platform_names.get(doc['_id'], f"Platform ID {doc['_id']}")
        print(f"   {platform_name}: {doc['count']:,} games")
    
    # Top genres
    print("\n🎯 Top 5 Genres:")
    pipeline = [
        {"$unwind": "$genres"},
        {"$group": {"_id": "$genres", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
        {"$limit": 5}
    ]
    
    genre_names = {32: "Indie", 31: "Adventure", 13: "Simulator", 15: "Strategy",
                   12: "RPG", 4: "Action", 5: "Shooter", 9: "Puzzle", 14: "Sport"}
    
    for doc in db.games.aggregate(pipeline):
        genre_name = genre_names.get(doc['_id'], f"Genre ID {doc['_id']}")
        print(f"   {genre_name}: {doc['count']:,} games")
    
    # Recent games
    one_year_ago = int(datetime.datetime.now().timestamp()) - (365 * 24 * 60 * 60)
    recent = db.games.count_documents({"first_release_date": {"$gte": one_year_ago}})
    print(f"\n📅 Games released in the last year: {recent:,}")
    
    print("="*70)


def run_chat():
    """Main chat loop."""
    print_banner()
    
    while True:
        print_menu()
        choice = input("\nEnter your choice (1-8): ").strip()
        
        if choice == "1":
            search_by_name()
        elif choice == "2":
            get_personalized_recommendations()
        elif choice == "3":
            view_trending_games()
        elif choice == "4":
            browse_by_genre()
        elif choice == "5":
            browse_by_platform()
        elif choice == "6":
            view_top_rated()
        elif choice == "7":
            show_statistics()
        elif choice == "8":
            print("\n" + "="*70)
            print("👋 Thanks for using Game Recommender!")
            print("Happy gaming! 🎮")
            print("="*70 + "\n")
            close_connection()
            break
        else:
            print("\n❌ Invalid choice! Please enter 1-8.")
        
        input("\nPress Enter to continue...")


if __name__ == "__main__":
    try:
        run_chat()
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!")
        close_connection()
    except Exception as e:
        print(f"\n❌ An error occurred: {e}")
        close_connection()