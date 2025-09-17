from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, JSON
from sqlalchemy.sql import func
from app.core.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(String, default="student")  # student or admin
    profile_complete = Column(Boolean, default=False)
    
    # Profile information
    phone = Column(String, nullable=True)
    location = Column(String, nullable=True)
    bio = Column(Text, nullable=True)
    
    # Professional links
    github_url = Column(String, nullable=True)
    linkedin_url = Column(String, nullable=True)
    codechef_url = Column(String, nullable=True)
    leetcode_url = Column(String, nullable=True)
    hackerrank_url = Column(String, nullable=True)
    portfolio_url = Column(String, nullable=True)
    resume_path = Column(String, nullable=True)
    
    # Interests and preferences
    interests = Column(JSON, default=list)  # List of interests
    domains = Column(JSON, default=list)    # List of preferred domains
    work_areas = Column(JSON, default=list) # List of work areas
    preferred_locations = Column(JSON, default=list) # List of preferred locations
    work_type = Column(String, nullable=True) # remote, onsite, hybrid, any
    skills = Column(JSON, default=list)     # List of skills
    projects = Column(JSON, default=list)   # List of projects
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_login = Column(DateTime(timezone=True), nullable=True)
    
    # Account status
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
