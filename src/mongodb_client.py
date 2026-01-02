import os
from pymongo import MongoClient
from pymongo.database import Database
from dotenv import load_dotenv

load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017/")
DATABASE_NAME = os.getenv("DATABASE_NAME", "game_recommender")

_client = None
_db = None


def get_db() -> Database:
    """Get MongoDB database connection."""
    global _client, _db
    
    if _db is not None:
        return _db
    
    _client = MongoClient(MONGODB_URI)
    _db = _client[DATABASE_NAME]
    
    return _db


def close_connection():
    """Close MongoDB connection."""
    global _client
    if _client:
        _client.close()
        _client = None