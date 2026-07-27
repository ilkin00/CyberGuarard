from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, or_
from typing import List, Optional
from datetime import datetime, timedelta
from app import models, auth
from app.database import get_db
from app.utils.cache import cache, invalidate_cache
import slugify

router = APIRouter(prefix="/api/forum", tags=["forum"])

# ============================================
# 📂 FORUM KATEGORİLERİ
# ============================================

@router.get("/categories")
def get_categories(db: Session = Depends(get_db)):
    """Forum kategorilerini getir"""
    categories = db.query(models.ForumCategory).filter(
        models.ForumCategory.is_active == True
    ).order_by(models.ForumCategory.order).all()
    
    # Manuel serialize
    return [
        {
            "id": c.id,
            "name": c.name,
            "slug": c.slug,
            "description": c.description,
            "icon": c.icon,
            "color": c.color,
            "order": c.order,
            "is_active": c.is_active,
            "created_at": c.created_at
        }
        for c in categories
    ]
