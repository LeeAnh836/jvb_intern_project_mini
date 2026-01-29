# 🔐 Auth API Demo

Một ứng dụng API authentication hiện đại được xây dựng với **FastAPI**, **PostgreSQL**, **Redis** và **JWT**, hoàn toàn dockerized để dễ dàng deploy.

## ✨ Tính năng

- ✅ **User Authentication** - Đăng ký, đăng nhập, đăng xuất
- 🔑 **JWT Tokens** - Access Token & Refresh Token với expiration time
- 🔐 **Password Hashing** - Bcrypt with SHA256 pre-hashing cho password dài
- 👥 **Role-based Access Control** - Admin & User roles
- 🟢 **User Online Status** - Theo dõi trạng thái online/offline của user (Redis)
- ⏱️ **Token Blacklist** - Invalidate tokens khi logout (Redis)
- 🗄️ **PostgreSQL Database** - Persistent data storage
- 📚 **Auto API Documentation** - Swagger UI tại `/docs`
- 🐳 **Docker & Docker Compose** - One-command deployment

## 📋 Yêu cầu hệ thống

### Cách 1: Chạy trực tiếp (Local)
- Python 3.11+
- PostgreSQL 15+
- Redis 7+

### Cách 2: Chạy với Docker (Recommended)
- Docker Desktop
- Docker Compose

## 🚀 Hướng dẫn cài đặt

### Option A: Chạy với Docker (Recommended) ⭐

#### 1. Clone repository
```bash
git clone <repository-url>
cd auth_api_demo
```

#### 2. Cấu hình environment
Tạo file `.env` từ `.env.example`:
```bash
cp .env.example .env
```

Hoặc chỉnh sửa file `.env` với các giá trị của bạn:
```env
# JWT Configuration
SECRET_KEY=your-secret-key-here-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# Admin Emails (cách nhau bằng dấu phẩy)
ADMIN_EMAILS=admin@example.com,admin2@example.com

# PostgreSQL Database Configuration
DATABASE_URL=postgresql://postgres:123456@postgres:5432/auth_db

# Redis Configuration (for Docker environment)
REDIS_HOST=redis
REDIS_PORT=6379
REDIS_DB=0
REDIS_PASSWORD=

# Application Settings
DEBUG=True
```

#### 3. Build và chạy Docker
```bash
# Chạy tất cả containers (Backend, PostgreSQL, Redis)
docker-compose up -d

# Hoặc rebuild nếu có thay đổi code
docker-compose up -d --build
```

#### 4. Kiểm tra logs
```bash
# Xem logs của backend
docker logs backend -f

# Xem logs của tất cả containers
docker-compose logs -f
```

#### 5. Truy cập API
- 📖 **API Documentation**: http://127.0.0.1:8000/docs
- 🔗 **API Endpoints**: http://127.0.0.1:8000/api/

---

### Option B: Chạy Local (Development)

#### 1. Tạo virtual environment
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# hoặc
venv\Scripts\activate  # Windows
```

#### 2. Cài đặt dependencies
```bash
pip install -r requirements.txt
```

#### 3. Cấu hình environment
```bash
cp .env.example .env
```

Sửa `.env` cho local development:
```env
DATABASE_URL=postgresql://postgres:123456@127.0.0.1:5432/auth_db
REDIS_HOST=127.0.0.1
REDIS_PORT=6379
```

#### 4. Tạo databases
Đảm bảo PostgreSQL đang chạy, rồi chạy:
```bash
python -c "from core.database import init_db; init_db()"
```

#### 5. Chạy server
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

---

## 📚 API Endpoints

### Authentication Endpoints
**Base URL**: `http://127.0.0.1:8000/api`

#### 1. **Ping** (Check server status)
```http
GET /auth/ping
```
**Response:**
```json
{
  "message": "pong"
}
```

---

#### 2. **Register** (Đăng ký tài khoản)
```http
POST /auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "securepassword123",
  "full_name": "John Doe"
}
```

**Response (201):**
```json
{
  "id": "d2c453c8-53a3-498e-b1a0-16cb2a8bfbf5",
  "email": "user@example.com",
  "full_name": "John Doe",
  "role": "user",
  "is_active": true,
  "create_at": "2026-01-29T03:58:46.625713Z"
}
```

**Errors:**
- `400`: Email đã được đăng ký
- `422`: Validation error

---

#### 3. **Login** (Đăng nhập)
```http
POST /auth/login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "securepassword123"
}
```

**Response (200):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**Errors:**
- `401`: Email hoặc password không chính xác
- `403`: Tài khoản bị vô hiệu hóa

---

#### 4. **Refresh Token** (Cấp access token mới)
```http
POST /auth/token/refresh
Content-Type: application/json

{
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Response (200):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

---

#### 5. **Logout** (Đăng xuất)
```http
POST /auth/logout
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Response (204):** No Content

---

### User Endpoints

#### 6. **Get Current User** (Lấy thông tin user hiện tại)
```http
GET /user/me
Authorization: Bearer <access_token>
```

**Response (200):**
```json
{
  "id": "d2c453c8-53a3-498e-b1a0-16cb2a8bfbf5",
  "email": "user@example.com",
  "full_name": "John Doe",
  "role": "user",
  "is_active": true
}
```

---

#### 7. **Get All Users** (Lấy danh sách tất cả users - Admin only)
```http
GET /user/all
Authorization: Bearer <admin_access_token>
```

**Response (200):**
```json
[
  {
    "id": "user-id-1",
    "email": "admin@example.com",
    "full_name": "Admin User",
    "role": "admin",
    "is_active": true
  },
  {
    "id": "user-id-2",
    "email": "user@example.com",
    "full_name": "John Doe",
    "role": "user",
    "is_active": true
  }
]
```

---

#### 8. **Get User Status** (Lấy trạng thái online/offline của user)
```http
GET /user/{user_id}/status
Authorization: Bearer <access_token>
```

**Response (200):**
```json
{
  "user_id": "d2c453c8-53a3-498e-b1a0-16cb2a8bfbf5",
  "email": "user@example.com",
  "full_name": "John Doe",
  "is_online": true,
  "offline_minutes": null,
  "last_activity": "2026-01-29T03:58:46.625713Z"
}
```

---

## 📐 Cấu trúc Project

```
auth_api_demo/
├── docker-compose.yml         # Docker Compose configuration
├── dockerfile                 # Docker image builder
├── main.py                    # FastAPI app entry point
├── requirements.txt           # Python dependencies
├── .env.example              # Environment variables template
├── .env                      # Environment variables (local)
├── README.md                 # Project documentation
│
├── core/
│   ├── config.py             # Configuration từ .env
│   ├── database.py           # SQLAlchemy setup
│   ├── dependencies.py       # FastAPI dependencies (authentication)
│   └── redis.py              # Redis client & managers
│
├── models/
│   └── user_model.py         # User SQLAlchemy model
│
├── schemas/
│   ├── user_schema.py        # User request/response schemas
│   └── token_schema.py       # Token schemas
│
├── routers/
│   ├── auth.py               # Authentication endpoints
│   └── users.py              # User endpoints
│
└── utils/
    ├── jwt_handler.py        # JWT token generation & validation
    └── password_hash.py      # Password hashing & verification
```

---

## 🔧 Cấu hình chi tiết

### PostgreSQL
- **Image**: `postgres:15`
- **Container**: `postgres`
- **Port**: `5432`
- **Database**: `auth_db`
- **User**: `postgres`
- **Password**: `123456`
- **Volume**: `postgres_data` (persistent)

### Redis
- **Image**: `redis:7`
- **Container**: `redis`
- **Port**: `6379`
- **Volume**: `redis_data` (persistent)

### Backend
- **Image**: `auth_api_demo-backend`
- **Container**: `backend`
- **Port**: `8000`
- **Uvicorn**: Auto-reload enabled
- **Volume**: `.` (project root) mounted at `/app`

---

## 🔑 JWT Token Configuration

### Access Token
- **Expiration**: 30 minutes (configurable via `ACCESS_TOKEN_EXPIRE_MINUTES`)
- **Payload**: `{sub: user_id, email: user_email, role: user_role}`
- **Usage**: API request authentication

### Refresh Token
- **Expiration**: 7 days (configurable via `REFRESH_TOKEN_EXPIRE_DAYS`)
- **Payload**: `{sub: user_id, email: user_email, type: "refresh"}`
- **Usage**: Lấy access token mới mà không cần đăng nhập lại

---

## 🔐 Password Security

- **Hashing Algorithm**: Bcrypt + SHA256 pre-hashing
- **Bcrypt Max**: 72 bytes
- **Logic**: 
  - Nếu password ≤ 72 bytes: Hash trực tiếp với Bcrypt
  - Nếu password > 72 bytes: Hash với SHA256 trước, rồi Bcrypt

---

## 🟢 User Online Status (Redis)

### Logic
- Khi user **login** → Đánh dấu online trong Redis (key expiry: 30 phút)
- Khi user **logout** → Xóa khỏi Redis
- Khi **access token expires** → Tự động offline (Redis key expiry)
- Endpoint `/user/{user_id}/status` kiểm tra status từ Redis

### Lợi ích
- ⚡ Realtime status tracking (no database queries)
- 💾 Automatic cleanup (Redis expiry)
- 🔄 Non-blocking (errors don't crash API)

---

## 🐛 Troubleshooting

### 1. Docker containers không start
```bash
# Kiểm tra logs
docker-compose logs

# Rebuild images
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

### 2. PostgreSQL connection error
```
Error: could not translate host name "postgres" to address
```
**Solution**: 
- Đảm bảo `DATABASE_URL` trong `.env` dùng `postgres` (tên service trong docker-compose)
- Nếu chạy local, dùng `127.0.0.1`
- Kiểm tra PostgreSQL container đang chạy: `docker ps`

### 3. Redis connection error
```
Error: ConnectionError: Error 111 connecting to 127.0.0.1:6379
```
**Solution**:
- Cập nhật `.env` với `REDIS_HOST=redis` (cho Docker)
- Kiểm tra Redis container: `docker ps | grep redis`
- API vẫn hoạt động nếu Redis fail (online status sẽ bị disabled)

### 4. API returns 500 error
```bash
# Xem logs chi tiết
docker logs backend -f

# Restart container
docker restart backend
```

### 5. Password hashing error
```
ValueError: password cannot be longer than 72 bytes
```
**Solution**: Password field có giới hạn 72 bytes trong schema (đã fix)

### 6. Token validation failed
```bash
# Kiểm tra SECRET_KEY trong .env
# Regenerate tokens và thử lại
```

---

## 📝 Example Usage

### 1. Đăng ký tài khoản
```bash
curl -X POST "http://127.0.0.1:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "MySecurePassword123",
    "full_name": "John Doe"
  }'
```

### 2. Đăng nhập
```bash
curl -X POST "http://127.0.0.1:8000/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "MySecurePassword123"
  }'
```

### 3. Lấy thông tin user (sử dụng access_token)
```bash
curl -X GET "http://127.0.0.1:8000/api/user/me" \
  -H "Authorization: Bearer <your_access_token>"
```

### 4. Kiểm tra user online status
```bash
curl -X GET "http://127.0.0.1:8000/api/user/{user_id}/status" \
  -H "Authorization: Bearer <your_access_token>"
```

### 5. Refresh access token
```bash
curl -X POST "http://127.0.0.1:8000/api/auth/token/refresh" \
  -H "Content-Type: application/json" \
  -d '{
    "refresh_token": "<your_refresh_token>"
  }'
```

### 6. Đăng xuất
```bash
curl -X POST "http://127.0.0.1:8000/api/auth/logout" \
  -H "Authorization: Bearer <your_access_token>"
```

---

## 🧪 Testing với Swagger UI

1. Truy cập: **http://127.0.0.1:8000/docs**
2. Tìm endpoint muốn test
3. Click "Try it out"
4. Điền dữ liệu
5. Click "Execute"

**Lưu ý**: Để test authenticated endpoints:
1. Register & Login trước để lấy access_token
2. Click nút 🔒 (Authorize) ở top right
3. Paste: `Bearer <your_access_token>`
4. Click "Authorize"
5. Test các endpoints

---

## 🛑 Stop & Clean up

### Dừng containers
```bash
docker-compose down
```

### Dừng và xóa volumes (data)
```bash
docker-compose down -v
```

### Xem running containers
```bash
docker ps
```

### Xem container logs
```bash
docker logs backend -f          # Backend logs
docker logs postgres -f         # PostgreSQL logs
docker logs redis -f            # Redis logs
```

---

## 📦 Technologies Used

| Technology | Version | Purpose |
|-----------|---------|---------|
| **FastAPI** | 0.104.1 | Web framework |
| **Uvicorn** | 0.24.0 | ASGI server |
| **SQLAlchemy** | 2.0.23 | ORM |
| **PostgreSQL** | 15 | Database |
| **Redis** | 7 | In-memory cache & token management |
| **Pydantic** | 2.5.0 | Data validation |
| **python-jose** | 3.3.0 | JWT handling |
| **passlib** | 1.7.4 | Password hashing |
| **bcrypt** | 4.1.1 | Password encryption |
| **psycopg2** | 2.9.9 | PostgreSQL driver |
| **Python** | 3.11 | Runtime |
| **Docker** | Latest | Containerization |

---

## 📄 Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `SECRET_KEY` | ❌ Required | JWT secret key |
| `ALGORITHM` | `HS256` | JWT algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `30` | Access token expiry |
| `REFRESH_TOKEN_EXPIRE_DAYS` | `7` | Refresh token expiry |
| `ADMIN_EMAILS` | `admin@example.com` | Comma-separated admin emails |
| `DATABASE_URL` | ❌ Required | PostgreSQL connection string |
| `REDIS_HOST` | `redis` | Redis hostname |
| `REDIS_PORT` | `6379` | Redis port |
| `REDIS_DB` | `0` | Redis database number |
| `REDIS_PASSWORD` | `` | Redis password (empty = no auth) |
| `DEBUG` | `True` | Debug mode |

---

## 🚀 Production Deployment

### Checklist
- [ ] Thay đổi `SECRET_KEY` thành giá trị random bảo mật
- [ ] Cập nhật `DATABASE_URL` đến production database
- [ ] Cập nhật `REDIS_HOST` & credentials
- [ ] Set `DEBUG=False`
- [ ] Cấu hình CORS với domain cụ thể
- [ ] Dùng HTTPS
- [ ] Setup reverse proxy (Nginx/Traefik)
- [ ] Configure monitoring & logging
- [ ] Backup database volumes

---

## 📞 Support

Nếu gặp vấn đề, kiểm tra:
1. Logs của containers: `docker logs <container_name>`
2. File `.env` đúng format
3. Cổng (8000, 5432, 6379) không bị chiếm dụng
4. Docker Desktop đang chạy

---

## 📄 License

MIT License - Free to use for personal and commercial projects

---

## 👨‍💻 Author

**Viết bởi**: Intern JVB - Week 1 Project

**Ngày tạo**: January 29, 2026

---

**Happy Coding! 🚀**
