#!/usr/bin/env python3
"""
Simple startup script for InternMatch Backend API
Run this from the backend directory: python start_server.py
"""
import os
import sys
from pathlib import Path

# Add the current directory to Python path so we can import app modules
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

# Set environment variables if .env file exists
env_file = current_dir / ".env"
if env_file.exists():
    try:
        from dotenv import load_dotenv
        load_dotenv(env_file)
        print("✅ Loaded environment variables from .env")
    except ImportError:
        print("⚠️  python-dotenv not installed, skipping .env file")

if __name__ == "__main__":
    import uvicorn
    from main import app
    
    # Get configuration from environment
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    reload = os.getenv("ENVIRONMENT", "development") == "development"
    
    print("🚀 Starting InternMatch API...")
    print(f"📍 Server: http://{host}:{port}")
    print(f"📚 API Documentation: http://{host}:{port}/docs")
    print(f"🔄 Auto-reload: {'Enabled' if reload else 'Disabled'}")
    print("=" * 50)
    
    try:
        uvicorn.run(
            "main:app",
            host=host,
            port=port,
            reload=reload,
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\n👋 Server stopped by user")
    except Exception as e:
        print(f"❌ Error starting server: {e}")
        sys.exit(1)
