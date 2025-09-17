from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient
from pymongo import IndexModel, ASCENDING
from app.core.config import settings
import asyncio

# MongoDB client
client = None
database = None

def get_database():
    """Get MongoDB database instance."""
    global client, database
    if client is None:
        client = MongoClient(
            settings.mongodb_url,
            serverSelectionTimeoutMS=10000,
            connectTimeoutMS=10000,
            socketTimeoutMS=10000,
            maxPoolSize=10,
            retryWrites=True,
            tlsAllowInvalidCertificates=True,
            tlsAllowInvalidHostnames=True
        )
        database = client[settings.database_name]
    return database

async def get_async_database():
    """Get async MongoDB database instance."""
    global client, database
    if client is None:
        client = AsyncIOMotorClient(
            settings.mongodb_url,
            serverSelectionTimeoutMS=10000,
            connectTimeoutMS=10000,
            socketTimeoutMS=10000,
            maxPoolSize=10,
            retryWrites=True,
            tlsAllowInvalidCertificates=True,
            tlsAllowInvalidHostnames=True
        )
        database = client[settings.database_name]
    return database

def close_database():
    """Close MongoDB connection."""
    global client
    if client:
        client.close()

# Collection names
USERS_COLLECTION = "users"

def create_user_indexes(db):
    """Create indexes for the users collection."""
    users_collection = db[USERS_COLLECTION]
    
    # Create indexes
    indexes = [
        IndexModel([("email", ASCENDING)], unique=True),
        IndexModel([("role", ASCENDING)]),
        IndexModel([("profile_complete", ASCENDING)]),
        IndexModel([("is_active", ASCENDING)]),
        IndexModel([("created_at", ASCENDING)])
    ]
    
    try:
        users_collection.create_indexes(indexes)
        print("✅ User indexes created successfully")
    except Exception as e:
        print(f"⚠️  Warning: Could not create indexes: {e}")
