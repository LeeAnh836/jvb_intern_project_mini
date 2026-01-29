import redis
import json
from datetime import datetime, timezone
import os
from dotenv import load_dotenv

load_dotenv()

REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
REDIS_DB = int(os.getenv("REDIS_DB", "0"))
REDIS_PASSWORD = os.getenv("REDIS_PASSWORD", None)

# Khởi tạo Redis client
redis_client = redis.Redis(
    host=REDIS_HOST,
    port=REDIS_PORT,
    db=REDIS_DB,
    password=REDIS_PASSWORD,
    decode_responses=True
)

class RedisTokenManager:
    """Quản lý token blacklist trong Redis"""
    
    @staticmethod
    def blacklist_token(token: str, exp_timestamp: float):
        """Thêm token vào blacklist"""
        try:
            # Sử dụng timezone.utc để tính TTL chính xác
            ttl = int(exp_timestamp - datetime.now(timezone.utc).timestamp())
            if ttl > 0:
                redis_client.setex(f"blacklist:{token}", ttl, "true")
            else:
                print(f"⚠️  Token already expired, TTL: {ttl}")
        except Exception as e:
            print(f"⚠️  Error blacklisting token: {e}")
    
    @staticmethod
    def is_token_blacklisted(token: str) -> bool:
        """Kiểm tra token có bị blacklist không"""
        try:
            return redis_client.exists(f"blacklist:{token}") > 0
        except Exception as e:
            print(f"⚠️  Error checking token blacklist: {e}")
            return False


class RedisUserManager:
    """Quản lý trạng thái online/offline của user trong Redis"""
    
    @staticmethod
    def set_user_online(user_id: str):
        """Đánh dấu user đang online"""
        try:
            redis_client.setex(f"user_online:{user_id}", 3600, json.dumps({
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "status": "online"
            }))
        except Exception as e:
            print(f"⚠️  Error setting user online: {e}")
    
    @staticmethod
    def is_user_online(user_id: str) -> bool:
        """Kiểm tra user có online không"""
        try:
            return redis_client.exists(f"user_online:{user_id}") > 0
        except Exception as e:
            print(f"⚠️  Error checking user online status: {e}")
            return False
    
    @staticmethod
    def get_user_last_activity(user_id: str) -> dict:
        """Lấy thông tin hoạt động cuối cùng của user"""
        try:
            data = redis_client.get(f"user_online:{user_id}")
            if data:
                return json.loads(data)
            return None
        except Exception as e:
            print(f"⚠️  Error getting user activity: {e}")
            return None
    
    @staticmethod
    def remove_user_online(user_id: str):
        """Xóa user khỏi online status"""
        try:
            redis_client.delete(f"user_online:{user_id}")
        except Exception as e:
            print(f"⚠️  Error removing user online: {e}")


def get_redis_client():
    """Trả về Redis client"""
    return redis_client
