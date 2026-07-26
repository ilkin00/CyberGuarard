from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_
from typing import List, Optional
from datetime import datetime, timedelta
from app import models, auth
from app.database import get_db

router = APIRouter(prefix="/admin", tags=["admin"])

# ============================================
# 📊 İSTATİSTİKLER
# ============================================

@router.get("/stats")
async def get_stats(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Admin dashboard istatistikleri"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin yetkisi gerekli")
    
    total_users = db.query(models.User).count()
    total_news = db.query(models.News).count()
    total_forum_posts = db.query(models.ForumPost).count()
    total_transactions = db.query(models.Transaction).count()
    
    # Toplam gelir
    total_revenue = db.query(models.Transaction).filter(
        models.Transaction.transaction_type == "subscription",
        models.Transaction.status == "completed"
    ).with_entities(func.sum(models.Transaction.amount)).scalar() or 0
    
    return {
        "total_users": total_users,
        "total_news": total_news,
        "total_forum_posts": total_forum_posts,
        "total_transactions": total_transactions,
        "total_revenue": float(total_revenue),
        "timestamp": datetime.now().isoformat()
    }

# ============================================
# 👤 KULLANICI YÖNETİMİ
# ============================================

@router.get("/users")
async def get_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    search: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Kullanıcı listesi"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin yetkisi gerekli")
    
    query = db.query(models.User)
    
    if search:
        query = query.filter(
            or_(
                models.User.username.ilike(f"%{search}%"),
                models.User.email.ilike(f"%{search}%"),
                models.User.full_name.ilike(f"%{search}%")
            )
        )
    
    total = query.count()
    users = query.order_by(models.User.created_at.desc()).offset(skip).limit(limit).all()
    
    return {
        "total": total,
        "users": [
            {
                "id": u.id,
                "username": u.username,
                "email": u.email,
                "full_name": u.full_name,
                "is_admin": u.is_admin,
                "is_active": u.is_active,
                "is_subscribed": u.is_subscribed,
                "created_at": u.created_at.isoformat() if u.created_at else None
            }
            for u in users
        ]
    }

@router.get("/users/{user_id}")
async def get_user_detail(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Kullanıcı detayı"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin yetkisi gerekli")
    
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Kullanıcı bulunamadı")
    
    wallet = db.query(models.Wallet).filter(models.Wallet.user_id == user_id).first()
    
    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "full_name": user.full_name,
        "is_admin": user.is_admin,
        "is_active": user.is_active,
        "is_subscribed": user.is_subscribed,
        "subscription_end_date": user.subscription_end_date.isoformat() if user.subscription_end_date else None,
        "created_at": user.created_at.isoformat() if user.created_at else None,
        "balance": wallet.balance if wallet else 0
    }

@router.put("/users/{user_id}")
async def update_user(
    user_id: int,
    data: dict,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Kullanıcı güncelle"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin yetkisi gerekli")
    
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Kullanıcı bulunamadı")
    
    allowed_fields = ["is_admin", "is_subscribed", "is_active", "full_name"]
    for field in allowed_fields:
        if field in data:
            setattr(user, field, data[field])
    
    db.commit()
    db.refresh(user)
    
    return {"message": "Kullanıcı güncellendi", "user_id": user_id}

@router.delete("/users/{user_id}")
async def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Kullanıcı sil"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin yetkisi gerekli")
    
    if user_id == current_user.id:
        raise HTTPException(status_code=400, detail="Kendinizi silemezsiniz")
    
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Kullanıcı bulunamadı")
    
    db.query(models.Wallet).filter(models.Wallet.user_id == user_id).delete()
    db.delete(user)
    db.commit()
    
    return {"message": "Kullanıcı silindi"}

# ============================================
# 📰 HABER YÖNETİMİ
# ============================================

@router.get("/news")
async def get_all_news(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    search: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Tüm haberleri listele"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin yetkisi gerekli")
    
    query = db.query(models.News)
    if search:
        query = query.filter(models.News.title.ilike(f"%{search}%"))
    
    total = query.count()
    news = query.order_by(models.News.created_at.desc()).offset(skip).limit(limit).all()
    
    return {
        "total": total,
        "news": [
            {
                "id": n.id,
                "title": n.title,
                "content": n.content[:200] + "..." if len(n.content) > 200 else n.content,
                "is_premium": n.is_premium,
                "is_published": n.is_published,
                "view_count": n.view_count,
                "created_at": n.created_at.isoformat() if n.created_at else None,
                "author": n.author.username if n.author else None
            }
            for n in news
        ]
    }

@router.put("/news/{news_id}/toggle")
async def toggle_news_publish(
    news_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Haber yayın durumunu değiştir"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin yetkisi gerekli")
    
    news = db.query(models.News).filter(models.News.id == news_id).first()
    if not news:
        raise HTTPException(status_code=404, detail="Haber bulunamadı")
    
    news.is_published = not news.is_published
    db.commit()
    
    return {
        "message": f"Haber {'yayınlandı' if news.is_published else 'yayından kaldırıldı'}",
        "is_published": news.is_published
    }

@router.delete("/news/{news_id}")
async def delete_news_admin(
    news_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Haber sil"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin yetkisi gerekli")
    
    news = db.query(models.News).filter(models.News.id == news_id).first()
    if not news:
        raise HTTPException(status_code=404, detail="Haber bulunamadı")
    
    db.delete(news)
    db.commit()
    
    return {"message": "Haber silindi"}

# ============================================
# 💰 CÜZDAN VE İŞLEMLER
# ============================================

@router.get("/wallets")
async def get_all_wallets(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Tüm cüzdanları listele"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin yetkisi gerekli")
    
    wallets = db.query(models.Wallet).offset(skip).limit(limit).all()
    total = db.query(models.Wallet).count()
    
    return {
        "total": total,
        "wallets": [
            {
                "id": w.id,
                "user_id": w.user_id,
                "username": w.user.username if w.user else None,
                "balance": w.balance
            }
            for w in wallets
        ]
    }

@router.get("/transactions")
async def get_all_transactions(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    transaction_type: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Tüm işlemleri listele"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin yetkisi gerekli")
    
    query = db.query(models.Transaction)
    if transaction_type:
        query = query.filter(models.Transaction.transaction_type == transaction_type)
    
    total = query.count()
    transactions = query.order_by(models.Transaction.created_at.desc()).offset(skip).limit(limit).all()
    
    return {
        "total": total,
        "transactions": [
            {
                "id": t.id,
                "amount": t.amount,
                "transaction_type": t.transaction_type,
                "description": t.description,
                "status": t.status,
                "created_at": t.created_at.isoformat() if t.created_at else None,
                "wallet_id": t.wallet_id
            }
            for t in transactions
        ]
    }

# ============================================
# 🏷️ FORUM YÖNETİMİ
# ============================================

@router.get("/forum")
async def get_all_forum_posts(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Tüm forum gönderilerini listele"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin yetkisi gerekli")
    
    posts = db.query(models.ForumPost).offset(skip).limit(limit).all()
    total = db.query(models.ForumPost).count()
    
    return {
        "total": total,
        "posts": [
            {
                "id": p.id,
                "title": p.title,
                "content": p.content[:200] + "..." if len(p.content) > 200 else p.content,
                "view_count": p.view_count,
                "is_pinned": p.is_pinned,
                "is_locked": p.is_locked,
                "created_at": p.created_at.isoformat() if p.created_at else None,
                "author": p.author.username if p.author else None
            }
            for p in posts
        ]
    }

# ============================================
# 📂 KATEGORİ YÖNETİMİ
# ============================================

@router.post("/categories")
async def create_category_admin(
    category_data: dict,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Yeni kategori oluştur (Admin)"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin yetkisi gerekli")
    
    # Aynı isimde kategori var mı kontrol et
    existing = db.query(models.NewsCategory).filter(
        models.NewsCategory.name == category_data.get("name")
    ).first()
    
    if existing:
        raise HTTPException(status_code=400, detail="Bu isimde kategori zaten var")
    
    new_category = models.NewsCategory(
        name=category_data.get("name"),
        description=category_data.get("description"),
        icon=category_data.get("icon", "📰")
    )
    db.add(new_category)
    db.commit()
    db.refresh(new_category)
    
    return new_category

@router.put("/categories/{category_id}")
async def update_category_admin(
    category_id: int,
    category_data: dict,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Kategori güncelle (Admin)"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin yetkisi gerekli")
    
    category = db.query(models.NewsCategory).filter(
        models.NewsCategory.id == category_id
    ).first()
    
    if not category:
        raise HTTPException(status_code=404, detail="Kategori bulunamadı")
    
    allowed_fields = ["name", "description", "icon"]
    for field in allowed_fields:
        if field in category_data:
            setattr(category, field, category_data[field])
    
    db.commit()
    db.refresh(category)
    
    return category

@router.delete("/categories/{category_id}")
async def delete_category_admin(
    category_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Kategori sil (Admin)"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin yetkisi gerekli")
    
    category = db.query(models.NewsCategory).filter(
        models.NewsCategory.id == category_id
    ).first()
    
    if not category:
        raise HTTPException(status_code=404, detail="Kategori bulunamadı")
    
    # Kategoride haber var mı kontrol et
    news_count = db.query(models.News).filter(
        models.News.category_id == category_id
    ).count()
    
    if news_count > 0:
        raise HTTPException(
            status_code=400, 
            detail=f"Bu kategoride {news_count} haber var. Önce haberleri silin veya başka kategoriye taşıyın."
        )
    
    db.delete(category)
    db.commit()
    
    return {"message": "Kategori silindi"}

# ============================================
# 📂 KATEGORİ YÖNETİMİ
# ============================================

@router.post("/categories")
async def create_category_admin(
    category_data: dict,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Yeni kategori oluştur (Admin)"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin yetkisi gerekli")
    
    # Aynı isimde kategori var mı kontrol et
    existing = db.query(models.NewsCategory).filter(
        models.NewsCategory.name == category_data.get("name")
    ).first()
    
    if existing:
        raise HTTPException(status_code=400, detail="Bu isimde kategori zaten var")
    
    new_category = models.NewsCategory(
        name=category_data.get("name"),
        description=category_data.get("description"),
        icon=category_data.get("icon", "📰")
    )
    db.add(new_category)
    db.commit()
    db.refresh(new_category)
    
    return new_category

@router.put("/categories/{category_id}")
async def update_category_admin(
    category_id: int,
    category_data: dict,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Kategori güncelle (Admin)"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin yetkisi gerekli")
    
    category = db.query(models.NewsCategory).filter(
        models.NewsCategory.id == category_id
    ).first()
    
    if not category:
        raise HTTPException(status_code=404, detail="Kategori bulunamadı")
    
    allowed_fields = ["name", "description", "icon"]
    for field in allowed_fields:
        if field in category_data:
            setattr(category, field, category_data[field])
    
    db.commit()
    db.refresh(category)
    
    return category

@router.delete("/categories/{category_id}")
async def delete_category_admin(
    category_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Kategori sil (Admin)"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin yetkisi gerekli")
    
    category = db.query(models.NewsCategory).filter(
        models.NewsCategory.id == category_id
    ).first()
    
    if not category:
        raise HTTPException(status_code=404, detail="Kategori bulunamadı")
    
    # Kategoride haber var mı kontrol et
    news_count = db.query(models.News).filter(
        models.News.category_id == category_id
    ).count()
    
    if news_count > 0:
        raise HTTPException(
            status_code=400, 
            detail=f"Bu kategoride {news_count} haber var. Önce haberleri silin veya başka kategoriye taşıyın."
        )
    
    db.delete(category)
    db.commit()
    
    return {"message": "Kategori silindi"}

# ============================================
# 💬 FORUM YÖNETİMİ
# ============================================

@router.get("/forum")
async def get_all_forum_posts(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Tüm forum gönderilerini listele"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin yetkisi gerekli")
    
    query = db.query(models.ForumPost)
    total = query.count()
    posts = query.order_by(models.ForumPost.created_at.desc()).offset(skip).limit(limit).all()
    
    return {
        "total": total,
        "posts": [
            {
                "id": p.id,
                "title": p.title,
                "content": p.content[:200] + "..." if len(p.content) > 200 else p.content,
                "view_count": p.view_count,
                "like_count": p.like_count,
                "is_pinned": p.is_pinned,
                "is_locked": p.is_locked,
                "created_at": p.created_at.isoformat() if p.created_at else None,
                "author": p.author.username if p.author else None,
                "category": p.category.name if p.category else "Genel",
                "reply_count": len(p.replies) if p.replies else 0
            }
            for p in posts
        ]
    }

@router.put("/forum/{post_id}")
async def update_forum_post(
    post_id: int,
    data: dict,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Forum gönderisini güncelle"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin yetkisi gerekli")
    
    post = db.query(models.ForumPost).filter(models.ForumPost.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Gönderi bulunamadı")
    
    allowed_fields = ["title", "content", "is_pinned", "is_locked", "category_id"]
    for field in allowed_fields:
        if field in data:
            setattr(post, field, data[field])
    
    db.commit()
    db.refresh(post)
    
    return {"message": "Gönderi güncellendi", "post_id": post_id}

@router.delete("/forum/{post_id}")
async def delete_forum_post(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Forum gönderisini sil"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin yetkisi gerekli")
    
    post = db.query(models.ForumPost).filter(models.ForumPost.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Gönderi bulunamadı")
    
    # Önce cevapları sil
    db.query(models.ForumReply).filter(models.ForumReply.post_id == post_id).delete()
    
    db.delete(post)
    db.commit()
    
    return {"message": "Gönderi silindi"}
