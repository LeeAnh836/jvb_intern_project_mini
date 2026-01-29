from passlib.context import CryptContext
import hashlib

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """Hash password use bcrypt
    
    Note: Bcrypt có giới hạn 72 bytes. Nếu password dài hơn,
    ta sẽ hash nó với SHA256 trước rồi mới đưa vào bcrypt.
    """
    # Nếu password dài hơn 72 bytes, hash với SHA256 trước
    if len(password.encode('utf-8')) > 72:
        password = hashlib.sha256(password.encode()).hexdigest()
    
    return pwd_context.hash(password)

def verify_password(plain_password:str, hashed_password:str) -> bool:
    """Verify password với hash"""
    # Áp dụng logic tương tự: nếu password dài hơn 72 bytes, hash với SHA256
    if len(plain_password.encode('utf-8')) > 72:
        plain_password = hashlib.sha256(plain_password.encode()).hexdigest()
    
    return pwd_context.verify(plain_password, hashed_password)


# test
# hashed = hash_password("matkhau123")
# print(verify_password("matkhau123", hashed))
# print(verify_password("123matkhau", hashed))

