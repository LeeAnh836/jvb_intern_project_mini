from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from datetime import timedelta
from core.database import get_db
from core.redis import RedisTokenManager, RedisUserManager
from models.user_model import User
from schemas.user_schema import UserRegister, UserLogin, UserResponse
from schemas.token_schema import Token, RefreshTokenRequest
from utils.jwt_handler import create_access_token, create_refresh_token, decode_token
from utils.password_hash import hash_password, verify_password
from core.dependencies import get_current_user
from core.config import ACCESS_TOKEN_EXPIRE_MINUTES, ADMIN_EMAILS

router = APIRouter(tags=["auth"])


@router.get("/ping")
async def ping():
    """Kiểm tra server có hoạt động không"""
    return {"message": "pong"}


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserRegister, db: Session = Depends(get_db)):
    """Đăng ký tài khoản mới"""
    
    # Kiểm tra email đã tồn tại
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Kiểm tra email có phải admin không
    user_email_lower = user_data.email.lower()
    user_role = "admin" if user_email_lower in ADMIN_EMAILS else "user"
    
    # Tạo user mới
    hashed_password = hash_password(user_data.password)
    new_user = User(
        email=user_data.email,
        hashed_password=hashed_password,
        full_name=user_data.full_name or user_data.email.split("@")[0],
        role=user_role
    )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    return new_user


@router.post("/login", response_model=Token)
async def login(credentials: UserLogin, db: Session = Depends(get_db)):
    """Đăng nhập và lấy tokens"""
    
    # Tìm user bằng email
    user = db.query(User).filter(User.email == credentials.email).first()
    
    if not user or not verify_password(credentials.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )
    
    # Tạo tokens
    access_token = create_access_token(
        data={"sub": user.id, "email": user.email, "role": user.role}
    )
    refresh_token = create_refresh_token(
        data={"sub": user.id, "email": user.email}
    )
    
    # Đánh dấu user online (optional - Redis có thể không chạy)
    try:
        RedisUserManager.set_user_online(user.id)
    except Exception as e:
        print(f"⚠️  Redis error (non-blocking): {e}")
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }


@router.post("/token/refresh", response_model=Token)
async def refresh_token(
    request: RefreshTokenRequest,
    db: Session = Depends(get_db)
):
    """Cấp lại access token mới từ refresh token"""
    
    # Decode refresh token
    payload = decode_token(request.refresh_token)
    
    # Kiểm tra token type
    if payload.get("type") != "refresh":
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
    
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Tạo access token mới
    new_access_token = create_access_token(
        data={"sub": user.id, "email": user.email, "role": user.role}
    )
    
    return {
        "access_token": new_access_token,
        "refresh_token": request.refresh_token,
        "token_type": "bearer"
    }


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    current_user: User = Depends(get_current_user),
    credentials: HTTPAuthorizationCredentials = Depends(HTTPBearer())
):
    """Đăng xuất - invalidate access token"""
    
    token = credentials.credentials
    
    try:
        payload = decode_token(token)
        exp_timestamp = payload.get("exp")
        
        if exp_timestamp:
            # Blacklist token hiện tại
            RedisTokenManager.blacklist_token(token, exp_timestamp)
            print(f"✅ Token blacklisted for user {current_user.id}")
        
        # Xóa user khỏi online status
        RedisUserManager.remove_user_online(current_user.id)
        print(f"✅ User {current_user.id} marked offline")
    except Exception as e:
        print(f"❌ Logout error for user {current_user.id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Logout failed - could not revoke token"
        )
    
    return None