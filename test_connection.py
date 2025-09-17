#!/usr/bin/env python3
"""
Test MongoDB connection and basic operations
"""
import os
import sys
from pathlib import Path

# Add the app directory to Python path
app_dir = Path(__file__).parent / "app"
sys.path.insert(0, str(app_dir))

# Set environment variables if .env file exists
env_file = Path(__file__).parent / ".env"
if env_file.exists():
    from dotenv import load_dotenv
    load_dotenv(env_file)

def test_mongodb_connection():
    """Test MongoDB connection and basic operations."""
    try:
        from app.core.database import get_database, create_user_indexes
        from app.core.config import settings
        
        print("🔌 Testing MongoDB connection...")
        print(f"📊 Database: {settings.database_name}")
        print(f"🌐 MongoDB URL: {settings.mongodb_url[:50]}...")
        
        # Get database connection
        db = get_database()
        
        # Test connection
        db.command('ping')
        print("✅ MongoDB connection successful!")
        
        # Create indexes
        print("📋 Creating indexes...")
        create_user_indexes(db)
        print("✅ Indexes created successfully!")
        
        # Test basic operations
        print("🧪 Testing basic operations...")
        users_collection = db.users
        
        # Count existing users
        user_count = users_collection.count_documents({})
        print(f"👥 Existing users in database: {user_count}")
        
        # Test insert (optional)
        test_user = {
            "email": "test@example.com",
            "name": "Test User",
            "hashed_password": "test_hash",
            "role": "student",
            "profile_complete": False,
            "is_active": True,
            "is_verified": False
        }
        
        # Check if test user exists
        existing_test = users_collection.find_one({"email": "test@example.com"})
        if not existing_test:
            result = users_collection.insert_one(test_user)
            print(f"✅ Test user created with ID: {result.inserted_id}")
            
            # Clean up test user
            users_collection.delete_one({"_id": result.inserted_id})
            print("🧹 Test user cleaned up")
        else:
            print("ℹ️  Test user already exists, skipping creation")
        
        print("\n🎉 All tests passed! MongoDB is ready to use.")
        return True
        
    except Exception as e:
        print(f"❌ Error testing MongoDB connection: {e}")
        return False

if __name__ == "__main__":
    success = test_mongodb_connection()
    sys.exit(0 if success else 1)
