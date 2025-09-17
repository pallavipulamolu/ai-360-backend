#!/usr/bin/env python3
"""
Simple startup script that works around MongoDB connection issues
"""
import os
import sys
from pathlib import Path

# Add the current directory to Python path
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

# Set environment variables
os.environ.setdefault("MONGODB_URL", "mongodb+srv://vamsidulam11:vamsi2005121@cluster0.4kq3vjn.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0")
os.environ.setdefault("DATABASE_NAME", "ai360")
os.environ.setdefault("SECRET_KEY", "your-secret-key-change-in-production")
os.environ.setdefault("ALGORITHM", "HS256")
os.environ.setdefault("ACCESS_TOKEN_EXPIRE_MINUTES", "30")
os.environ.setdefault("ALLOWED_ORIGINS", "http://localhost:3000,http://localhost:8080,http://127.0.0.1:8080")
os.environ.setdefault("ENVIRONMENT", "development")

if __name__ == "__main__":
    try:
        import uvicorn
        from main import app
        
        print("🚀 Starting InternMatch API...")
        print("📍 Server: http://0.0.0.0:8000")
        print("📚 API Documentation: http://0.0.0.0:8000/docs")
        print("🔄 Auto-reload: Enabled")
        print("=" * 50)
        
        uvicorn.run(
            "main:app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\n👋 Server stopped by user")
    except Exception as e:
        print(f"❌ Error starting server: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
