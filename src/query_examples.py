"""
Example queries for the MongoDB games database.
Run with: docker-compose exec app python -m src.query_examples
"""

from src.mongodb_client import get_db, close_connection
from pprint import pprint
import datetime


def example_1_search_by_name():
    """Example 1: Search games by name (case-insensitive)."""
    db = get_db()
    search_term = "Zelda"
    
    games = db.games.find(
        {"name": {"$regex": search_term, "$options": "i"}},
        limit=5
    ).sort("total_rating", -1)
    
    print(f"\n{'='*70}")
    print(f"EXAMPLE 1: Games matching '{search_term}' (sorted by rating)")
    print('='*70)
    
    for game in games:
        rating = game.get('total_rating', 0) or 0
        year = None
        if game.get('first_release_date'):
            year = datetime.datetime.fromtimestamp(game['first_release_date']).year
        
        print(f"• {game['name']}")
        print(f"  Rating: {rating:.1f}/100")
        if year:
            print(f"  Year: {year}")
        print(f"  URL: {game.get('url', 'N/A')}")
        print()


def example_2_top_pc_games():
    """Example 2: Top rated PC games."""
    db = get_db()
    
    games = db.games.find({
        "platforms": 6,  # PC
        "total_rating": {"$exists": True, "$ne": None}
    }).sort("total_rating", -1).limit(10)
    
    print(f"\n{'='*70}")
    print("EXAMPLE 2: Top 10 Rated PC Games")
    print('='*70)
    
    for i, game in enumerate(games, 1):
        rating = game.get('total_rating', 0)
        print(f"{i}. {game['name']} - {rating:.1f}/100")


def example_3_recent_switch_games():
    """Example 3: Recent Nintendo Switch games."""
    db = get_db()
    
    # Games from last 2 years
    two_years_ago = int(datetime.datetime.now().timestamp()) - (2 * 365 * 24 * 60 * 60)
    
    games = db.games.find({
        "platforms": 130,  # Nintendo Switch
        "first_release_date": {"$gte": two_years_ago},
        "total_rating": {"$exists": True}
    }).sort("total_rating", -1).limit(10)
    
    print(f"\n{'='*70}")
    print("EXAMPLE 3: Top Recent Nintendo Switch Games (Last 2 Years)")
    print('='*70)
    
    for game in games:
        rating = game.get('total_rating', 0)
        year = datetime.datetime.fromtimestamp(game['first_release_date']).year
        print(f"• {game['name']} ({year}) - {rating:.1f}/100")


def example_4_indie_rpg_games():
    """Example 4: Indie RPG games with good ratings."""
    db = get_db()
    
    games = db.games.find({
        "genres": {"$all": [32, 12]},  # Indie (32) AND RPG (12)
        "total_rating": {"$gte": 80}
    }).sort("total_rating", -1).limit(10)
    
    print(f"\n{'='*70}")
    print("EXAMPLE 4: Top Indie RPG Games (Rating >= 80)")
    print('='*70)
    
    for game in games:
        rating = game.get('total_rating', 0)
        platforms = game.get('platforms', [])
        print(f"• {game['name']} - {rating:.1f}/100")
        print(f"  Platforms: {len(platforms)} platform(s)")
        print()


def example_5_multiplayer_games():
    """Example 5: Top multiplayer games."""
    db = get_db()
    
    games = db.games.find({
        "game_modes": {"$in": [2, 3]},  # Multiplayer (2) or Co-op (3)
        "total_rating": {"$gte": 85}
    }).sort("total_rating", -1).limit(10)
    
    print(f"\n{'='*70}")
    print("EXAMPLE 5: Top Multiplayer/Co-op Games (Rating >= 85)")
    print('='*70)
    
    for game in games:
        rating = game.get('total_rating', 0)
        modes = game.get('game_modes', [])
        mode_str = "Multiplayer" if 2 in modes else ""
        if 3 in modes:
            mode_str += " + Co-op" if mode_str else "Co-op"
        print(f"• {game['name']} - {rating:.1f}/100 ({mode_str})")


def example_6_games_by_year():
    """Example 6: Top games released in a specific year."""
    db = get_db()
    
    year = 2023
    start = int(datetime.datetime(year, 1, 1).timestamp())
    end = int(datetime.datetime(year, 12, 31, 23, 59, 59).timestamp())
    
    games = db.games.find({
        "first_release_date": {"$gte": start, "$lte": end},
        "total_rating": {"$exists": True}
    }).sort("total_rating", -1).limit(10)
    
    print(f"\n{'='*70}")
    print(f"EXAMPLE 6: Top Games Released in {year}")
    print('='*70)
    
    for game in games:
        rating = game.get('total_rating', 0)
        release_date = datetime.datetime.fromtimestamp(
            game['first_release_date']
        ).strftime('%Y-%m-%d')
        print(f"• {game['name']} ({release_date}) - {rating:.1f}/100")


def example_7_adventure_games_multiple_platforms():
    """Example 7: Adventure games available on multiple platforms."""
    db = get_db()
    
    games = db.games.find({
        "genres": 31,  # Adventure
        "platforms": {"$exists": True},
        "total_rating": {"$gte": 80}
    }).sort("total_rating", -1).limit(10)
    
    print(f"\n{'='*70}")
    print("EXAMPLE 7: Top Adventure Games (Multi-platform, Rating >= 80)")
    print('='*70)
    
    platform_names = {6: "PC", 48: "PS4", 49: "Xbox One", 130: "Switch", 
                     167: "PS5", 169: "Xbox Series X|S"}
    
    for game in games:
        rating = game.get('total_rating', 0)
        platforms = game.get('platforms', [])
        platform_list = [platform_names.get(p, f"ID:{p}") for p in platforms[:4]]
        
        print(f"• {game['name']} - {rating:.1f}/100")
        print(f"  Available on: {', '.join(platform_list)}")
        if len(platforms) > 4:
            print(f"  (+{len(platforms)-4} more platforms)")
        print()


def example_8_puzzle_games_mobile():
    """Example 8: Puzzle games on mobile platforms."""
    db = get_db()
    
    games = db.games.find({
        "genres": 9,  # Puzzle
        "platforms": {"$in": [34, 39]},  # Android (34) or iOS (39)
        "total_rating": {"$exists": True}
    }).sort("total_rating", -1).limit(10)
    
    print(f"\n{'='*70}")
    print("EXAMPLE 8: Top Mobile Puzzle Games")
    print('='*70)
    
    for game in games:
        rating = game.get('total_rating', 0)
        platforms = game.get('platforms', [])
        mobile = []
        if 34 in platforms:
            mobile.append("Android")
        if 39 in platforms:
            mobile.append("iOS")
        
        print(f"• {game['name']} - {rating:.1f}/100")
        print(f"  Mobile: {', '.join(mobile)}")
        print()


def example_9_games_with_summary():
    """Example 9: Highly rated games with descriptions."""
    db = get_db()
    
    games = db.games.find({
        "summary": {"$exists": True, "$ne": None, "$ne": ""},
        "total_rating": {"$gte": 90}
    }).sort("total_rating", -1).limit(5)
    
    print(f"\n{'='*70}")
    print("EXAMPLE 9: Highly Rated Games with Descriptions (Rating >= 90)")
    print('='*70)
    
    for game in games:
        rating = game.get('total_rating', 0)
        summary = game.get('summary', '')[:200] + "..." if len(game.get('summary', '')) > 200 else game.get('summary', '')
        
        print(f"\n• {game['name']} - {rating:.1f}/100")
        print(f"  {summary}")


def example_10_aggregation_by_genre():
    """Example 10: Average rating by genre (aggregation)."""
    db = get_db()
    
    pipeline = [
        {"$unwind": "$genres"},
        {"$match": {"total_rating": {"$exists": True, "$ne": None}}},
        {
            "$group": {
                "_id": "$genres",
                "avg_rating": {"$avg": "$total_rating"},
                "count": {"$sum": 1}
            }
        },
        {"$match": {"count": {"$gte": 100}}},  # At least 100 games
        {"$sort": {"avg_rating": -1}},
        {"$limit": 10}
    ]
    
    print(f"\n{'='*70}")
    print("EXAMPLE 10: Average Rating by Genre (min 100 games)")
    print('='*70)
    
    genre_names = {
        4: "Action", 5: "Shooter", 8: "Platformer", 9: "Puzzle",
        10: "Racing", 12: "RPG", 13: "Simulator", 14: "Sport",
        15: "Strategy", 31: "Adventure", 32: "Indie", 33: "Arcade"
    }
    
    for doc in db.games.aggregate(pipeline):
        genre_id = doc['_id']
        genre_name = genre_names.get(genre_id, f"Genre ID {genre_id}")
        print(f"{genre_name:15} - {doc['avg_rating']:.2f}/100 ({doc['count']:,} games)")


def example_11_ps5_exclusives():
    """Example 11: PS5 games with high ratings."""
    db = get_db()
    
    games = db.games.find({
        "platforms": 167,  # PS5
        "total_rating": {"$gte": 85}
    }).sort("total_rating", -1).limit(10)
    
    print(f"\n{'='*70}")
    print("EXAMPLE 11: Top PS5 Games (Rating >= 85)")
    print('='*70)
    
    for game in games:
        rating = game.get('total_rating', 0)
        year = None
        if game.get('first_release_date'):
            year = datetime.datetime.fromtimestamp(game['first_release_date']).year
        
        year_str = f" ({year})" if year else ""
        print(f"• {game['name']}{year_str} - {rating:.1f}/100")


def example_12_strategy_games_singleplayer():
    """Example 12: Strategy games with single-player mode."""
    db = get_db()
    
    games = db.games.find({
        "genres": 15,  # Strategy
        "game_modes": 1,  # Single-player
        "total_rating": {"$gte": 75}
    }).sort("total_rating", -1).limit(10)
    
    print(f"\n{'='*70}")
    print("EXAMPLE 12: Top Single-Player Strategy Games (Rating >= 75)")
    print('='*70)
    
    for game in games:
        rating = game.get('total_rating', 0)
        platforms = game.get('platforms', [])
        print(f"• {game['name']} - {rating:.1f}/100")
        print(f"  Available on {len(platforms)} platform(s)")
        print()


def example_13_games_by_rating_count():
    """Example 13: Most popular games (by rating count)."""
    db = get_db()
    
    games = db.games.find({
        "rating_count": {"$exists": True, "$ne": None},
        "total_rating": {"$exists": True}
    }).sort("rating_count", -1).limit(10)
    
    print(f"\n{'='*70}")
    print("EXAMPLE 13: Most Popular Games (by number of ratings)")
    print('='*70)
    
    for game in games:
        rating = game.get('total_rating', 0)
        count = game.get('rating_count', 0)
        print(f"• {game['name']} - {rating:.1f}/100")
        print(f"  {count:,} ratings")
        print()


def example_14_complex_filter():
    """Example 14: Complex multi-criteria search."""
    db = get_db()
    
    # Find: RPG games on PC or Switch, released after 2020, high rating
    since_2020 = int(datetime.datetime(2020, 1, 1).timestamp())
    
    games = db.games.find({
        "genres": 12,  # RPG
        "platforms": {"$in": [6, 130]},  # PC or Switch
        "first_release_date": {"$gte": since_2020},
        "total_rating": {"$gte": 80}
    }).sort("total_rating", -1).limit(10)
    
    print(f"\n{'='*70}")
    print("EXAMPLE 14: Complex Filter - RPGs on PC/Switch since 2020 (Rating >= 80)")
    print('='*70)
    
    for game in games:
        rating = game.get('total_rating', 0)
        year = datetime.datetime.fromtimestamp(game['first_release_date']).year
        platforms = game.get('platforms', [])
        
        platform_str = []
        if 6 in platforms:
            platform_str.append("PC")
        if 130 in platforms:
            platform_str.append("Switch")
        
        print(f"• {game['name']} ({year}) - {rating:.1f}/100")
        print(f"  Platforms: {', '.join(platform_str)}")
        print()


def example_15_text_search():
    """Example 15: Text search in game summaries."""
    db = get_db()
    
    keyword = "space"
    
    games = db.games.find({
        "$or": [
            {"name": {"$regex": keyword, "$options": "i"}},
            {"summary": {"$regex": keyword, "$options": "i"}}
        ],
        "total_rating": {"$gte": 75}
    }).sort("total_rating", -1).limit(10)
    
    print(f"\n{'='*70}")
    print(f"EXAMPLE 15: Games about '{keyword}' (Rating >= 75)")
    print('='*70)
    
    for game in games:
        rating = game.get('total_rating', 0)
        print(f"• {game['name']} - {rating:.1f}/100")


def database_statistics():
    """Show overall database statistics."""
    db = get_db()
    
    total = db.games.count_documents({})
    with_ratings = db.games.count_documents({"total_rating": {"$exists": True, "$ne": None}})
    
    print(f"\n{'='*70}")
    print("DATABASE STATISTICS")
    print('='*70)
    print(f"Total games: {total:,}")
    print(f"Games with ratings: {with_ratings:,}")
    print(f"Games without ratings: {total - with_ratings:,}")
    
    # Average rating
    pipeline = [
        {"$match": {"total_rating": {"$exists": True, "$ne": None}}},
        {"$group": {"_id": None, "avg": {"$avg": "$total_rating"}}}
    ]
    result = list(db.games.aggregate(pipeline))
    if result:
        print(f"Average rating: {result[0]['avg']:.2f}/100")


if __name__ == "__main__":
    print("\n" + "="*70)
    print("🎮 MONGODB GAME DATABASE - QUERY EXAMPLES")
    print("="*70)
    print(f"Total Games in Database: 346,715")
    print("="*70)
    
    # Run all examples
    database_statistics()
    example_1_search_by_name()
    example_2_top_pc_games()
    example_3_recent_switch_games()
    example_4_indie_rpg_games()
    example_5_multiplayer_games()
    example_6_games_by_year()
    example_7_adventure_games_multiple_platforms()
    example_8_puzzle_games_mobile()
    example_9_games_with_summary()
    example_10_aggregation_by_genre()
    example_11_ps5_exclusives()
    example_12_strategy_games_singleplayer()
    example_13_games_by_rating_count()
    example_14_complex_filter()
    example_15_text_search()
    
    close_connection()
    
    print("\n" + "="*70)
    print("✅ All examples completed!")
    print("="*70)
    print("\nYou can modify these examples in: src/query_examples.py")
    print("="*70 + "\n")