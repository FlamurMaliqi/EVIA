from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from ..dependencies import get_session, get_current_admin_user, get_current_admin_user, get_password_hash
from ..models import User, BaseInteractionUser
from typing import Annotated, List

users_router = APIRouter()

class UserListResponse(BaseModel):
    users: List[BaseInteractionUser]

class UserUpdate(BaseModel):
    email: str
    full_name: str
    disabled: bool
    is_admin: bool

class PasswordChange(BaseModel):
    new_password: str

@users_router.put("/admin/users/{username}", response_model=BaseInteractionUser)
async def update_user(
    username: str,
    user_update: UserUpdate,
    current_user: User = Depends(get_current_admin_user),
    session: AsyncSession = Depends(get_session)
):
    """
    Update a user's information. Only accessible by admin users.
    """
    # Get the user to update
    stmt = select(User).where(User.username == username)
    result = await session.execute(stmt)
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Update user fields
    user.email = user_update.email
    user.full_name = user_update.full_name
    user.disabled = user_update.disabled
    user.is_admin = user_update.is_admin

    try:
        session.add(user)
        await session.commit()
        await session.refresh(user)
        return user
    except Exception as e:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

@users_router.delete("/admin/users/{username}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    username: str,
    current_user: User = Depends(get_current_admin_user),
    session: AsyncSession = Depends(get_session)
):
    """
    Delete a user. Only accessible by admin users.
    """
    # Get the user to delete
    stmt = select(User).where(User.username == username)
    result = await session.execute(stmt)
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Prevent self-deletion
    if user.username == current_user.username:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete your own account"
        )

    try:
        await session.delete(user)
        await session.commit()
    except Exception as e:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

@users_router.post("/admin/users/{username}/change-password", status_code=status.HTTP_200_OK)
async def change_password(
    username: str,
    password_change: PasswordChange,
    current_user: User = Depends(get_current_admin_user),
    session: AsyncSession = Depends(get_session)
):
    """
    Change a user's password. Only accessible by admin users.
    """
    # Get the user to update
    stmt = select(User).where(User.username == username)
    result = await session.execute(stmt)
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    try:
        # Hash the new password
        hashed_password = get_password_hash(password_change.new_password)
        
        # Update the password
        user.hashed_password = hashed_password
        session.add(user)
        await session.commit()
        
        return {"message": "Password changed successfully"}
    except Exception as e:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        ) 
    
@users_router.get("/admin/users/", response_model=UserListResponse)
async def get_all_users(
    current_user: Annotated[BaseInteractionUser, Depends(get_current_admin_user)],
    session: AsyncSession = Depends(get_session),
):
    """Get all users. Only accessible by admin users."""
    stmt = select(User.username, User.email, User.full_name, User.is_admin)
    result = await session.exec(stmt)
    users = result.all()
    # Convert tuple results to BaseInteractionUser objects
    user_list = [
        BaseInteractionUser(
            username=user[0],
            email=user[1],
            full_name=user[2],
            is_admin=user[3]
        )
        for user in users
    ]
    return {"users": user_list}
