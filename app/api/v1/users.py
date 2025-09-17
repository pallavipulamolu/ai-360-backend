from fastapi import APIRouter, Depends, HTTPException, status
from bson import ObjectId
from datetime import datetime
from app.core.database import get_database, USERS_COLLECTION
from app.schemas.user import UserResponse, UserUpdate, ProfileCompletion
from app.api.dependencies import get_current_active_user, get_admin_user

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserResponse)
async def get_my_profile(current_user: dict = Depends(get_current_active_user)):
    """
    Get current user's profile information.
    """
    return current_user


@router.put("/me", response_model=UserResponse)
async def update_my_profile(
    user_update: UserUpdate,
    current_user: dict = Depends(get_current_active_user)
):
    """
    Update current user's profile information.
    """
    db = get_database()
    user_collection = db[USERS_COLLECTION]
    
    # Update only provided fields
    update_data = user_update.dict(exclude_unset=True)
    update_data["updated_at"] = datetime.utcnow()
    
    # Update user in database
    result = user_collection.update_one(
        {"_id": ObjectId(current_user["_id"])},
        {"$set": update_data}
    )
    
    if result.modified_count == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to update profile"
        )
    
    # Get updated user
    updated_user = user_collection.find_one({"_id": ObjectId(current_user["_id"])})
    updated_user["id"] = str(updated_user["_id"])
    
    return updated_user


@router.post("/me/complete-profile", response_model=UserResponse)
async def complete_profile(
    profile_data: ProfileCompletion,
    current_user: dict = Depends(get_current_active_user)
):
    """
    Complete user's profile with professional information.
    This marks the profile as complete.
    """
    db = get_database()
    user_collection = db[USERS_COLLECTION]
    
    # Update profile data
    update_data = profile_data.dict(exclude_unset=True)
    update_data["profile_complete"] = True
    update_data["updated_at"] = datetime.utcnow()
    
    # Update user in database
    result = user_collection.update_one(
        {"_id": ObjectId(current_user["_id"])},
        {"$set": update_data}
    )
    
    if result.modified_count == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to complete profile"
        )
    
    # Get updated user
    updated_user = user_collection.find_one({"_id": ObjectId(current_user["_id"])})
    updated_user["id"] = str(updated_user["_id"])
    
    return updated_user


@router.get("/me/profile-status")
async def get_profile_status(current_user: dict = Depends(get_current_active_user)):
    """
    Get user's profile completion status.
    """
    return {
        "profile_complete": current_user.get("profile_complete", False),
        "completion_percentage": calculate_profile_completion(current_user)
    }


def calculate_profile_completion(user: dict) -> int:
    """
    Calculate profile completion percentage based on filled fields.
    """
    total_fields = 15  # Total important fields
    filled_fields = 0
    
    # Check basic info
    if user.get("name"): filled_fields += 1
    if user.get("phone"): filled_fields += 1
    if user.get("location"): filled_fields += 1
    if user.get("bio"): filled_fields += 1
    
    # Check professional links
    if user.get("github_url"): filled_fields += 1
    if user.get("linkedin_url"): filled_fields += 1
    if user.get("portfolio_url"): filled_fields += 1
    
    # Check interests and preferences
    if user.get("interests") and len(user["interests"]) > 0: filled_fields += 1
    if user.get("domains") and len(user["domains"]) > 0: filled_fields += 1
    if user.get("work_areas") and len(user["work_areas"]) > 0: filled_fields += 1
    if user.get("preferred_locations") and len(user["preferred_locations"]) > 0: filled_fields += 1
    if user.get("work_type"): filled_fields += 1
    if user.get("skills") and len(user["skills"]) > 0: filled_fields += 1
    if user.get("projects") and len(user["projects"]) > 0: filled_fields += 1
    if user.get("resume_path"): filled_fields += 1
    
    return int((filled_fields / total_fields) * 100)


@router.get("/", response_model=list[UserResponse])
async def get_all_users(
    skip: int = 0,
    limit: int = 100,
    current_user: dict = Depends(get_admin_user)
):
    """
    Get all users (admin only).
    """
    db = get_database()
    user_collection = db[USERS_COLLECTION]
    
    users = list(user_collection.find().skip(skip).limit(limit))
    for user in users:
        user["id"] = str(user["_id"])
    
    return users


@router.get("/{user_id}", response_model=UserResponse)
async def get_user_by_id(
    user_id: str,
    current_user: dict = Depends(get_admin_user)
):
    """
    Get user by ID (admin only).
    """
    db = get_database()
    user_collection = db[USERS_COLLECTION]
    
    try:
        user = user_collection.find_one({"_id": ObjectId(user_id)})
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        user["id"] = str(user["_id"])
        return user
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )


@router.delete("/{user_id}")
async def delete_user(
    user_id: str,
    current_user: dict = Depends(get_admin_user)
):
    """
    Delete user by ID (admin only).
    """
    db = get_database()
    user_collection = db[USERS_COLLECTION]
    
    try:
        result = user_collection.delete_one({"_id": ObjectId(user_id)})
        if result.deleted_count == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        return {"message": "User deleted successfully"}
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
