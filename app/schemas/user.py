from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime
from bson import ObjectId


# Base user schema
class UserBase(BaseModel):
    email: EmailStr
    name: str
    role: str = "student"


# User creation schema
class UserCreate(UserBase):
    password: str


# User update schema
class UserUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    bio: Optional[str] = None
    github_url: Optional[str] = None
    linkedin_url: Optional[str] = None
    codechef_url: Optional[str] = None
    leetcode_url: Optional[str] = None
    hackerrank_url: Optional[str] = None
    portfolio_url: Optional[str] = None
    interests: Optional[List[str]] = None
    domains: Optional[List[str]] = None
    work_areas: Optional[List[str]] = None
    preferred_locations: Optional[List[str]] = None
    work_type: Optional[str] = None
    skills: Optional[List[str]] = None
    projects: Optional[List[Dict[str, Any]]] = None


# User response schema
class UserResponse(UserBase):
    id: str  # MongoDB ObjectId as string
    profile_complete: bool
    phone: Optional[str] = None
    location: Optional[str] = None
    bio: Optional[str] = None
    github_url: Optional[str] = None
    linkedin_url: Optional[str] = None
    codechef_url: Optional[str] = None
    leetcode_url: Optional[str] = None
    hackerrank_url: Optional[str] = None
    portfolio_url: Optional[str] = None
    interests: List[str] = []
    domains: List[str] = []
    work_areas: List[str] = []
    preferred_locations: List[str] = []
    work_type: Optional[str] = None
    skills: List[str] = []
    projects: List[Dict[str, Any]] = []
    is_active: bool
    is_verified: bool
    created_at: datetime
    updated_at: Optional[datetime] = None
    last_login: Optional[datetime] = None

    class Config:
        from_attributes = True
        json_encoders = {ObjectId: str}


# Login schema
class UserLogin(BaseModel):
    email: EmailStr
    password: str


# Token schema
class Token(BaseModel):
    access_token: str
    token_type: str


# Token data schema
class TokenData(BaseModel):
    email: Optional[str] = None


# Profile completion schema
class ProfileCompletion(BaseModel):
    phone: Optional[str] = None
    location: Optional[str] = None
    bio: Optional[str] = None
    github_url: Optional[str] = None
    linkedin_url: Optional[str] = None
    codechef_url: Optional[str] = None
    leetcode_url: Optional[str] = None
    hackerrank_url: Optional[str] = None
    portfolio_url: Optional[str] = None
    interests: List[str] = []
    domains: List[str] = []
    work_areas: List[str] = []
    preferred_locations: List[str] = []
    work_type: Optional[str] = None
    skills: List[str] = []
    projects: List[Dict[str, Any]] = []
