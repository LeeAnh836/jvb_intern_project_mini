from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timezone
from core.database import get_db
from core.redis import RedisUserManager
from models.user_model import User
from schemas.user_schema import UserResponse
from core.dependencies import get_current_user, verify_admin
from typing import List

router = APIRouter(tags=["users"])


@router.get("/user/me", response_model=UserResponse)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """Lấy thông tin người dùng hiện tại"""
    return current_user


@router.get("/user/all", response_model=List[UserResponse])
async def get_all_users(
    admin_user: User = Depends(verify_admin),
    db: Session = Depends(get_db)
):
    """Lấy danh sách tất cả người dùng (chỉ admin)"""
    users = db.query(User).all()
    return users


@router.get("/user/{user_id}/status")
async def get_user_status(
    user_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Lấy trạng thái online/offline của user (tính năng sáng tạo)"""
    
    # Kiểm tra user tồn tại
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Kiểm tra status online (optional - Redis có thể không chạy)
    is_online = False
    try:
        is_online = RedisUserManager.is_user_online(user_id)
    except Exception as e:
        print(f"Redis error (non-blocking): {e}")
        # Nếu Redis fail, mặc định user offline
        is_online = False
    
    # Tính thời gian offline
    last_activity = user.last_activity
    offline_minutes = None
    
    if not is_online and last_activity:
        time_diff = datetime.now(timezone.utc) - last_activity.replace(tzinfo=timezone.utc)
        offline_minutes = int(time_diff.total_seconds() / 60)
    
    return {
        "user_id": user_id,
        "email": user.email,
        "full_name": user.full_name,
        "is_online": is_online,
        "offline_minutes": offline_minutes,
        "last_activity": last_activity.isoformat() if last_activity else None
    }
