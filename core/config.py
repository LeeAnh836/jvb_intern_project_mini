from dotenv import load_dotenv
import os

load_dotenv()

#JWT 
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
REFRESH_TOKEN_EXPIRE_DAYS = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7"))



#postgres
DATABASE_URL = os.getenv("DATABASE_URL")
print(f"DATABASE_URL: {DATABASE_URL}")  # Xem có đúng không

if not DATABASE_URL:
    DATABASE_URL = "postgresql://myuser:123456@127.0.0.1:5432/auth_db"
    print(f"Using default: {DATABASE_URL}")

# Admin Emails - những email này sẽ được tạo với role admin
ADMIN_EMAILS = [
    email.strip().lower() 
    for email in os.getenv("ADMIN_EMAILS", "kemcute2k4@gmail.com").split(",")
]

# Application Settings
DEBUG = os.getenv("DEBUG", "False").lower() == "true"