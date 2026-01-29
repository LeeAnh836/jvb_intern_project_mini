from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from core.database import init_db
from routers import auth, users

# Khởi tạo FastAPI app
app = FastAPI(
    title="Auth API Demo",
    description="API với JWT Authentication, Redis, và PostgreSQL",
    version="1.0.0"
)

# Cấu hình CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Startup event
@app.on_event("startup")
async def startup():
    """Chạy khi server khởi động"""
    init_db()
    print("✅ Database initialized")
    print("✅ Server started successfully")


# Include routers
app.include_router(auth.router, prefix="/api/auth")
app.include_router(users.router, prefix="/api")


# Root endpoint
@app.get("/")
async def root():
    """API root"""
    return {
        "message": "Welcome to Auth API Demo",
        "docs": "/docs",
        "version": "1.0.0"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
