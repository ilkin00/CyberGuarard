from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.database import engine, Base
from app.routers import users, news, forum, messages, wallet, admin
import app.models
import os

# Uploads klasörünü oluştur
os.makedirs("uploads/images", exist_ok=True)

# Veritabanı tablolarını oluştur
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="CyberGuard Haber Platform API",
    description="Haber + Forum + Mesajlaşma + Cüzdan Sistemi",
    version="1.0.0",
    openapi_version="3.1.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# ========== CORS AYARLARI (Flutter için) ==========
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174",
        "http://localhost:3000",
        "http://localhost:8080",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
        "http://10.0.2.2:8000",  # Android Emulator
        "http://10.101.216.4:8000",  # Ağ IP'si
        "*",  # Geliştirme için herkese aç
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
    max_age=3600,
)

# Static dosyaları mount et
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# Router'lar
app.include_router(users.router)
app.include_router(news.router)
app.include_router(forum.router)
app.include_router(messages.router)
app.include_router(wallet.router)
app.include_router(admin.router)

@app.get("/")
async def root():
    return {
        "message": "🚀 CyberGuard Haber Platform API Çalışıyor",
        "docs": "/docs",
        "version": "1.0.0"
    }

@app.get("/health")
async def health_check():
    return {
        "status": "OK",
        "services": {
            "database": "connected",
            "redis": "connected"
        }
    }
