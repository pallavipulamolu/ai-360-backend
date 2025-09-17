from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.database import get_database, create_user_indexes
from app.api.v1 import api_router

# Initialize MongoDB and create indexes
try:
    # Force fresh connection by clearing any cached client
    from app.core.database import client, database
    if client:
        client.close()
    import app.core.database
    app.core.database.client = None
    app.core.database.database = None
    
    db = get_database()
    create_user_indexes(db)
    print("✅ MongoDB connected successfully")
except Exception as e:
    print(f"⚠️  MongoDB connection warning: {e}")
    print("🔄 Server will start but database operations may fail")

# Create FastAPI app
app = FastAPI(
    title="InternMatch API",
    description="Backend API for InternMatch - AI-powered internship platform",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(api_router, prefix="/api/v1")


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Welcome to InternMatch API",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "message": "API is running"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True if settings.environment == "development" else False
    )
