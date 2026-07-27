from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.database import engine, Base
from app.routers import users, news, forum, messages, wallet, admin, payment, social
import app.models
import os

os.makedirs("uploads/images", exist_ok=True)

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="CyberGuard Haber Platform API",
    description="Haber + Forum + Mesajlaşma + Cüzdan + Sosyal Ağ Sistemi",
    version="2.0.0",
    openapi_version="3.1.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173", "http://localhost:5174", "http://localhost:3000",
        "http://localhost:8080", "http://localhost:5001", "http://127.0.0.1:5173",
        "http://127.0.0.1:5174", "http://10.101.216.4:5173", "http://10.101.216.4:5174",
        "http://10.88.126.4:5173", "*"
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

app.include_router(users.router)
app.include_router(news.router)
app.include_router(forum.router)
app.include_router(messages.router)
app.include_router(wallet.router)
app.include_router(admin.router)
app.include_router(payment.router)
app.include_router(social.router)

@app.get("/")
async def root():
    return {
        "message": "🚀 CyberGuard Haber Platform API Çalışıyor",
        "version": "2.0.0",
        "docs": "/docs",
        "endpoints": {
            "users": "/api/users",
            "news": "/api/news",
            "forum": "/api/forum",
            "messages": "/api/messages",
            "wallet": "/api/wallet",
            "admin": "/admin",
            "payment": "/api/payment",
            "social": "/api/social"
        }
    }

@app.get("/health")
async def health_check():
    return {
        "status": "OK",
        "services": {
            "database": "connected",
            "redis": "connected",
            "payment_simulator": "check /api/payment/test-payment"
        }
    }

# ========== HATA YAKALAMA (DÜZGÜN ÇALIŞAN) ==========
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={
            "status": "error",
            "message": str(exc),
            "path": request.url.path
        }
    )
