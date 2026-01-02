import time
from typing import List, Dict
from src.igbd_client import igdb_request
from src.mongodb_client import get_db, close_connection


def fetch_games_batch(offset: int, limit: int = 500) -> List[Dict]:
    """Fetch a batch of games from IGDB API with only required fields."""
    query = f"""
        fields name, summary, total_rating, rating, rating_count, 
               platforms, genres, game_modes, themes, 
               first_release_date, url, slug, game_type, game_status;
        limit {limit};
        offset {offset};
    """
    
    try:
        return igdb_request(query)
    except Exception as e:
        print(f"❌ Error fetching batch at offset {offset}: {e}")
        return []


def populate_games_collection():
    """Populate MongoDB with all games from IGDB."""
    db = get_db()
    games_collection = db.games
    
    # Create indexes for better query performance
    print("📋 Creating indexes...")
    games_collection.create_index("slug", unique=True)
    games_collection.create_index("name")
    games_collection.create_index("platforms")
    games_collection.create_index("genres")
    games_collection.create_index("game_modes")
    games_collection.create_index("themes")
    games_collection.create_index("total_rating")
    games_collection.create_index("first_release_date")
    games_collection.create_index("game_type")
    games_collection.create_index("game_status")
    
    offset = 0
    batch_size = 500  # IGDB API limit is 500 per request
    total_inserted = 0
    total_updated = 0
    total_skipped = 0
    consecutive_empty = 0
    max_empty_batches = 3  # Stop after 3 consecutive empty batches
    
    print("🚀 Starting to fetch games from IGDB API...")
    print(f"📊 Batch size: {batch_size}\n")
    
    while consecutive_empty < max_empty_batches:
        print(f"⏳ Fetching batch at offset {offset}...")
        
        games = fetch_games_batch(offset, batch_size)
        
        if not games:
            consecutive_empty += 1
            print(f"⚠️  Empty batch ({consecutive_empty}/{max_empty_batches})")
            offset += batch_size
            continue
        
        consecutive_empty = 0  # Reset counter on successful fetch
        
        # Process games
        inserted = 0
        updated = 0
        skipped = 0
        
        for game in games:
            # Use slug as unique identifier, fallback to name if slug not available
            game_id = game.get("slug")
            
            if not game_id:
                # If no slug, create one from name
                name = game.get("name", "")
                if name:
                    game_id = name.lower().replace(" ", "-").replace(":", "")
                else:
                    skipped += 1
                    continue
            
            # Add custom _id field
            game["_id"] = game_id
            
            # Only keep the fields we care about
            filtered_game = {
                "_id": game_id,
                "name": game.get("name"),
                "summary": game.get("summary"),
                "total_rating": game.get("total_rating"),
                "rating": game.get("rating"),
                "rating_count": game.get("rating_count"),
                "platforms": game.get("platforms", []),
                "genres": game.get("genres", []),
                "game_modes": game.get("game_modes", []),
                "themes": game.get("themes", []),
                "first_release_date": game.get("first_release_date"),
                "url": game.get("url"),
                "slug": game.get("slug"),
                "game_type": game.get("game_type"),
                "game_status": game.get("game_status"),
            }
            
            try:
                # Try to insert, if exists then update
                result = games_collection.replace_one(
                    {"_id": game_id},
                    filtered_game,
                    upsert=True
                )
                
                if result.upserted_id:
                    inserted += 1
                elif result.modified_count > 0:
                    updated += 1
                    
            except Exception as e:
                print(f"❌ Error inserting game {game.get('name', 'Unknown')}: {e}")
                skipped += 1
        
        total_inserted += inserted
        total_updated += updated
        total_skipped += skipped
        
        print(f"✅ Processed {len(games)} games | Inserted: {inserted} | Updated: {updated} | Skipped: {skipped}")
        print(f"📊 Total: {total_inserted} inserted, {total_updated} updated, {total_skipped} skipped\n")
        
        offset += batch_size
        
        # Rate limiting - be nice to the API
        time.sleep(0.25)  # 250ms delay between requests
    
    print("\n" + "="*60)
    print(f"🎉 Population complete!")
    print(f"📊 Final stats:")
    print(f"   - Total games inserted: {total_inserted}")
    print(f"   - Total games updated: {total_updated}")
    print(f"   - Total games skipped: {total_skipped}")
    print(f"   - Total games in database: {games_collection.count_documents({})}")
    print("="*60)
    
    close_connection()


def show_collection_stats():
    """Display statistics about the games collection."""
    db = get_db()
    games_collection = db.games
    
    total_games = games_collection.count_documents({})
    
    print("\n📊 Database Statistics")
    print("="*60)
    print(f"Total games: {total_games}")
    
    # Count games with ratings
    with_rating = games_collection.count_documents({"total_rating": {"$exists": True, "$ne": None}})
    print(f"Games with ratings: {with_rating}")
    
    # Count by platform
    print("\n🎮 Top 10 Platforms:")
    pipeline = [
        {"$unwind": "$platforms"},
        {"$group": {"_id": "$platforms", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
        {"$limit": 10}
    ]
    for doc in games_collection.aggregate(pipeline):
        print(f"   Platform ID {doc['_id']}: {doc['count']} games")
    
    # Count by genre
    print("\n🎯 Top 10 Genres:")
    pipeline = [
        {"$unwind": "$genres"},
        {"$group": {"_id": "$genres", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
        {"$limit": 10}
    ]
    for doc in games_collection.aggregate(pipeline):
        print(f"   Genre ID {doc['_id']}: {doc['count']} games")
    
    # Count by game_type
    print("\n📦 Games by Type:")
    pipeline = [
        {"$group": {"_id": "$game_type", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}}
    ]
    for doc in games_collection.aggregate(pipeline):
        game_type = doc['_id'] if doc['_id'] is not None else "Unknown"
        print(f"   Type {game_type}: {doc['count']} games")
    
    # Average rating
    pipeline = [
        {"$match": {"total_rating": {"$exists": True, "$ne": None}}},
        {"$group": {"_id": None, "avg_rating": {"$avg": "$total_rating"}}}
    ]
    result = list(games_collection.aggregate(pipeline))
    if result:
        print(f"\n⭐ Average game rating: {result[0]['avg_rating']:.2f}/100")
    
    print("="*60)
    
    close_connection()


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "stats":
        show_collection_stats()
    else:
        populate_games_collection()