#!/usr/bin/env python3
"""
Fresh startup script that forces new MongoDB connection
"""
import os
import sys
from pathlib import Path

# Add the current directory to Python path
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

# Force environment variables
os.environ["MONGODB_URL"] = "mongodb+srv://vamsidulam11:vamsi2005121@cluster0.4kq3vjn.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0"
os.environ["DATABASE_NAME"] = "ai360"
os.environ["SECRET_KEY"] = "your-secret-key-change-in-production"
os.environ["ALGORITHM"] = "HS256"
os.environ["ACCESS_TOKEN_EXPIRE_MINUTES"] = "30"
os.environ["ALLOWED_ORIGINS"] = "http://localhost:3000,http://localhost:8080,http://127.0.0.1:8080"
os.environ["ENVIRONMENT"] = "development"

if __name__ == "__main__":
    try:
        import uvicorn
        from main import app
        
        print("🚀 Starting InternMatch API (Fresh Start)...")
        print("📍 Server: http://0.0.0.0:8000")
        print("📚 API Documentation: http://0.0.0.0:8000/docs")
        print("🔄 Auto-reload: Enabled")
        print("=" * 50)
        
        uvicorn.run(
            app,
            host="0.0.0.0",
            port=8000,
            reload=False,
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\n👋 Server stopped by user")
    except Exception as e:
        print(f"❌ Error starting server: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
