from fastapi import APIRouter
from app.api.v1 import auth, users, data_extraction

api_router = APIRouter()

api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(data_extraction.router)