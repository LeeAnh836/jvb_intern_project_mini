from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from core.database import get_db
from core.redis import RedisTokenManager
from utils.jwt_handler import decode_token
from models.user_model import User
from datetime import datetime, timezone

security = HTTPBearer()

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """Lấy user hiện tại từ JWT token"""
    
    token = credentials.credentials
    
    # Kiểm tra token có bị blacklist không
    try:
        if RedisTokenManager.is_token_blacklisted(token):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token has been revoked",
                headers={"WWW-Authenticate": "Bearer"},
            )
    except HTTPException:
        raise
    except Exception as e:
        print(f"⚠️  Redis error checking blacklist: {e}")
        print(f"ℹ️  Proceeding with token validation (Redis unavailable)")
    
    # Decode token
    payload = decode_token(token)
    
    # Kiểm tra token type
    if payload.get("type") != "access":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token type",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user_id = payload.get("sub")
    
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Lấy user từ database
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive",
        )
    
    # Cập nhật last_activity
    user.last_activity = datetime.now(timezone.utc)
    db.commit()
    
    return user


async def verify_admin(
    current_user: User = Depends(get_current_user),
) -> User:
    """Kiểm tra user có phải admin không"""
    
    if current_user.role.lower() != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admin can access this resource",
        )
    
    return current_user
