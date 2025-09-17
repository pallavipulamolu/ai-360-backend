from bson import ObjectId
from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field, EmailStr
from pymongo import IndexModel, ASCENDING


class PyObjectId(ObjectId):
    """Custom ObjectId type for Pydantic."""
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid objectid")
        return ObjectId(v)

    @classmethod
    def __get_pydantic_json_schema__(cls, field_schema):
        field_schema.update(type="string")
        return field_schema


class UserModel(BaseModel):
    """MongoDB User model."""
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    email: EmailStr = Field(..., unique=True, index=True)
    name: str
    hashed_password: str
    role: str = "student"  # student or admin
    profile_complete: bool = False
    
    # Profile information
    phone: Optional[str] = None
    location: Optional[str] = None
    bio: Optional[str] = None
    
    # Professional links
    github_url: Optional[str] = None
    linkedin_url: Optional[str] = None
    codechef_url: Optional[str] = None
    leetcode_url: Optional[str] = None
    hackerrank_url: Optional[str] = None
    portfolio_url: Optional[str] = None
    resume_path: Optional[str] = None
    
    # Interests and preferences
    interests: List[str] = []
    domains: List[str] = []
    work_areas: List[str] = []
    preferred_locations: List[str] = []
    work_type: Optional[str] = None
    skills: List[str] = []
    projects: List[Dict[str, Any]] = []
    
    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None
    last_login: Optional[datetime] = None
    
    # Account status
    is_active: bool = True
    is_verified: bool = False

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}
        json_schema_extra = {
            "example": {
                "email": "student@example.com",
                "name": "John Doe",
                "role": "student",
                "profile_complete": False,
                "interests": ["Web Development", "Machine Learning"],
                "domains": ["Technology", "Healthcare"],
                "skills": ["JavaScript", "Python", "React"]
            }
        }


class UserInDB(UserModel):
    """User model for database operations."""
    hashed_password: str


def create_user_indexes(db):
    """Create indexes for the users collection."""
    users_collection = db.users
    
    # Create indexes
    indexes = [
        IndexModel([("email", ASCENDING)], unique=True),
        IndexModel([("role", ASCENDING)]),
        IndexModel([("profile_complete", ASCENDING)]),
        IndexModel([("is_active", ASCENDING)]),
        IndexModel([("created_at", ASCENDING)])
    ]
    
    users_collection.create_indexes(indexes)
