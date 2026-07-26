#!/bin/bash

echo "⏳ Veritabanı migration yapılıyor..."
alembic upgrade head

echo "🚀 Uygulama başlatılıyor..."
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
