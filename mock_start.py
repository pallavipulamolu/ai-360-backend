#!/usr/bin/env python3
"""
Mock startup script that bypasses MongoDB for testing
"""
import os
import sys
from pathlib import Path

# Add the current directory to Python path
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

# Set environment variables
os.environ.setdefault("MONGODB_URL", "mongodb://localhost:27017")
os.environ.setdefault("DATABASE_NAME", "ai360")
os.environ.setdefault("SECRET_KEY", "your-secret-key-change-in-production")
os.environ.setdefault("ALGORITHM", "HS256")
os.environ.setdefault("ACCESS_TOKEN_EXPIRE_MINUTES", "30")
os.environ.setdefault("ALLOWED_ORIGINS", "http://localhost:3000,http://localhost:8080,http://127.0.0.1:8080")
os.environ.setdefault("ENVIRONMENT", "development")

if __name__ == "__main__":
    try:
        import uvicorn
        from fastapi import FastAPI
        from fastapi.middleware.cors import CORSMiddleware
        from datetime import datetime, timedelta
        import jwt
        from typing import Dict, Any
        
        # Create FastAPI app
        app = FastAPI(
            title="InternMatch API (Mock Mode)",
            description="Backend API for InternMatch - Mock mode for testing",
            version="1.0.0",
            docs_url="/docs",
            redoc_url="/redoc"
        )
        
        # Add CORS middleware
        app.add_middleware(
            CORSMiddleware,
            allow_origins=["http://localhost:3000", "http://localhost:8080", "http://127.0.0.1:8080"],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )
        
        # Mock user storage
        mock_users: Dict[str, Dict[str, Any]] = {}
        SECRET_KEY = "your-secret-key-change-in-production"
        ALGORITHM = "HS256"
        
        def create_access_token(data: dict):
            to_encode = data.copy()
            expire = datetime.utcnow() + timedelta(minutes=30)
            to_encode.update({"exp": expire})
            encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
            return encoded_jwt
        
        def verify_token(token: str):
            try:
                payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
                return payload
            except:
                return None
        
        @app.get("/")
        async def root():
            return {
                "message": "Welcome to InternMatch API (Mock Mode)",
                "version": "1.0.0",
                "docs": "/docs",
                "redoc": "/redoc"
            }
        
        @app.get("/health")
        async def health_check():
            return {"status": "healthy", "message": "API is running in mock mode"}
        
        @app.post("/api/v1/auth/register")
        async def register(user_data: dict):
            email = user_data.get("email")
            name = user_data.get("name")
            password = user_data.get("password")
            role = user_data.get("role", "student")
            
            if not email or not name or not password:
                return {"detail": "Missing required fields"}, 400
            
            if email in mock_users:
                return {"detail": "User already exists"}, 400
            
            user_id = f"user_{len(mock_users) + 1}"
            user = {
                "id": user_id,
                "email": email,
                "name": name,
                "role": role,
                "profile_complete": False,
                "is_active": True,
                "is_verified": False,
                "created_at": datetime.utcnow().isoformat(),
                "interests": [],
                "domains": [],
                "work_areas": [],
                "preferred_locations": [],
                "skills": [],
                "projects": []
            }
            
            mock_users[email] = user
            
            # Create token
            access_token = create_access_token({"sub": email})
            
            return {
                "access_token": access_token,
                "token_type": "bearer",
                "user": user
            }
        
        @app.post("/api/v1/auth/login")
        async def login(user_data: dict):
            email = user_data.get("email")
            password = user_data.get("password")
            
            if not email or not password:
                return {"detail": "Missing email or password"}, 400
            
            if email not in mock_users:
                return {"detail": "Invalid credentials"}, 401
            
            user = mock_users[email]
            
            # Create token
            access_token = create_access_token({"sub": email})
            
            return {
                "access_token": access_token,
                "token_type": "bearer"
            }
        
        @app.get("/api/v1/auth/me")
        async def get_current_user(authorization: str = None):
            if not authorization or not authorization.startswith("Bearer "):
                return {"detail": "Missing or invalid authorization header"}, 401
            
            token = authorization.split(" ")[1]
            payload = verify_token(token)
            
            if not payload:
                return {"detail": "Invalid token"}, 401
            
            email = payload.get("sub")
            if email not in mock_users:
                return {"detail": "User not found"}, 404
            
            return mock_users[email]
        
        @app.post("/api/v1/users/me/complete-profile")
        async def complete_profile(profile_data: dict, authorization: str = None):
            if not authorization or not authorization.startswith("Bearer "):
                return {"detail": "Missing or invalid authorization header"}, 401
            
            token = authorization.split(" ")[1]
            payload = verify_token(token)
            
            if not payload:
                return {"detail": "Invalid token"}, 401
            
            email = payload.get("sub")
            if email not in mock_users:
                return {"detail": "User not found"}, 404
            
            # Update user profile
            user = mock_users[email]
            user.update(profile_data)
            user["profile_complete"] = True
            user["updated_at"] = datetime.utcnow().isoformat()
            
            return user
        
        @app.get("/api/v1/users/me/profile-status")
        async def get_profile_status(authorization: str = None):
            if not authorization or not authorization.startswith("Bearer "):
                return {"detail": "Missing or invalid authorization header"}, 401
            
            token = authorization.split(" ")[1]
            payload = verify_token(token)
            
            if not payload:
                return {"detail": "Invalid token"}, 401
            
            email = payload.get("sub")
            if email not in mock_users:
                return {"detail": "User not found"}, 404
            
            user = mock_users[email]
            completion_percentage = 100 if user.get("profile_complete", False) else 0
            
            return {
                "profile_complete": user.get("profile_complete", False),
                "completion_percentage": completion_percentage
            }
        
        print("🚀 Starting InternMatch API (Mock Mode)...")
        print("📍 Server: http://0.0.0.0:8000")
        print("📚 API Documentation: http://0.0.0.0:8000/docs")
        print("🔄 Auto-reload: Enabled")
        print("⚠️  Running in MOCK MODE - No database required")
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
