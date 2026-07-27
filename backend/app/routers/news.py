from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, or_
from typing import List, Optional
from datetime import datetime, timedelta
import slugify
from app import models, auth
from app.schemas import (
    CategoryResponse, CategoryCreate,
    NewsCreate, NewsResponse, NewsUpdate,
    CommentCreate, CommentResponse,
    TagResponse, TagCreate
)
from app.database import get_db
from app.utils.cache import cache, invalidate_cache

router = APIRouter(prefix="/api/news", tags=["news"])

# ============================================
# 📂 KATEGORİ İŞLEMLERİ
# ============================================

@router.get("/categories", response_model=List[CategoryResponse])
@cache(key_prefix="categories", expire=3600)
def get_categories(
    db: Session = Depends(get_db),
    parent_id: Optional[int] = Query(None)
):
    """Tüm kategorileri getir"""
    query = db.query(models.Category).filter(models.Category.is_active == True)
    if parent_id is not None:
        query = query.filter(models.Category.parent_id == parent_id)
    else:
        query = query.filter(models.Category.parent_id.is_(None))
    
    categories = query.order_by(models.Category.order).all()
    
    # Manuel olarak JSON'a çevir
    result = []
    for cat in categories:
        result.append({
            "id": cat.id,
            "name": cat.name,
            "slug": cat.slug,
            "description": cat.description,
            "icon": cat.icon,
            "color": cat.color,
            "parent_id": cat.parent_id,
            "order": cat.order or 0,
            "is_active": cat.is_active,
            "created_at": cat.created_at
        })
    
    return result

@router.post("/categories", response_model=CategoryResponse)
def create_category(
    category: CategoryCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Yeni kategori oluştur (Admin)"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin yetkisi gerekli")
    
    slug = slugify.slugify(category.name)
    db_category = models.Category(**category.model_dump(), slug=slug)
    db.add(db_category)
    db.commit()
    db.refresh(db_category)
    
    invalidate_cache("categories*")
    return db_category

# ============================================
# 📰 HABER İŞLEMLERİ
# ============================================

@router.post("/", response_model=NewsResponse)
def create_news(
    news: NewsCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Yeni haber oluştur (Admin)"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin yetkisi gerekli")
    
    slug = slugify.slugify(news.title)
    existing = db.query(models.News).filter(models.News.slug == slug).first()
    if existing:
        slug = f"{slug}-{datetime.now().strftime('%Y%m%d%H%M%S')}"
    
    db_news = models.News(
        title=news.title,
        content=news.content,
        slug=slug,
        excerpt=news.excerpt,
        cover_image=news.cover_image,
        images=news.images or [],
        video_url=news.video_url,
        is_premium=news.is_premium,
        is_published=news.is_published,
        is_featured=news.is_featured,
        is_breaking=news.is_breaking,
        is_trending=news.is_trending,
        is_editor_pick=news.is_editor_pick,
        is_sponsored=news.is_sponsored,
        category_id=news.category_id,
        author_id=current_user.id
    )
    
    if news.is_published:
        db_news.published_at = datetime.now()
    
    db.add(db_news)
    db.commit()
    db.refresh(db_news)
    
    invalidate_cache("news_list*")
    invalidate_cache("news_detail*")
    return db_news

@router.get("/")
@cache(key_prefix="news_list", expire=60)
def get_news(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    category_id: Optional[int] = Query(None),
    tag_id: Optional[int] = Query(None),
    author_id: Optional[int] = Query(None),
    search: Optional[str] = Query(None),
    is_published: Optional[bool] = Query(True),
    is_premium: Optional[bool] = Query(None),
    is_featured: Optional[bool] = Query(None),
    is_breaking: Optional[bool] = Query(None),
    is_trending: Optional[bool] = Query(None),
    is_editor_pick: Optional[bool] = Query(None),
    from_date: Optional[datetime] = Query(None),
    to_date: Optional[datetime] = Query(None),
    order_by: str = Query("created_at"),
    order_dir: str = Query("desc"),
    db: Session = Depends(get_db),
    current_user: Optional[models.User] = Depends(auth.get_current_user_optional)
):
    """Haberleri filtreleyerek getir"""
    query = db.query(models.News).options(
        joinedload(models.News.author),
        joinedload(models.News.category)
    )
    
    if is_published is not None:
        query = query.filter(models.News.is_published == is_published)
    if category_id:
        query = query.filter(models.News.category_id == category_id)
    if author_id:
        query = query.filter(models.News.author_id == author_id)
    if is_premium is not None:
        query = query.filter(models.News.is_premium == is_premium)
    if is_featured is not None:
        query = query.filter(models.News.is_featured == is_featured)
    if is_breaking is not None:
        query = query.filter(models.News.is_breaking == is_breaking)
    if is_trending is not None:
        query = query.filter(models.News.is_trending == is_trending)
    if is_editor_pick is not None:
        query = query.filter(models.News.is_editor_pick == is_editor_pick)
    if search:
        query = query.filter(
            or_(
                models.News.title.ilike(f"%{search}%"),
                models.News.content.ilike(f"%{search}%"),
                models.News.excerpt.ilike(f"%{search}%")
            )
        )
    if tag_id:
        query = query.join(models.NewsTag).filter(models.NewsTag.tag_id == tag_id)
    if from_date:
        query = query.filter(models.News.created_at >= from_date)
    if to_date:
        query = query.filter(models.News.created_at <= to_date)
    
    if not current_user or not current_user.is_subscribed:
        query = query.filter(models.News.is_premium == False)
    
    # Sıralama
    if order_by == "view_count":
        query = query.order_by(models.News.view_count.desc() if order_dir == "desc" else models.News.view_count.asc())
    elif order_by == "like_count":
        query = query.order_by(models.News.like_count.desc() if order_dir == "desc" else models.News.like_count.asc())
    elif order_by == "published_at":
        query = query.order_by(models.News.published_at.desc() if order_dir == "desc" else models.News.published_at.asc())
    else:
        query = query.order_by(models.News.created_at.desc() if order_dir == "desc" else models.News.created_at.asc())
    
    total = query.count()
    news = query.offset(skip).limit(limit).all()
    
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "news": news
    }

@router.get("/featured")
@cache(key_prefix="news_featured", expire=300)
def get_featured_news(
    limit: int = Query(5, ge=1, le=10),
    db: Session = Depends(get_db)
):
    """Manşet haberleri getir"""
    news = db.query(models.News).options(
        joinedload(models.News.author),
        joinedload(models.News.category)
    ).filter(
        models.News.is_published == True,
        models.News.is_featured == True
    ).order_by(
        models.News.published_at.desc()
    ).limit(limit).all()
    return news

@router.get("/breaking")
@cache(key_prefix="news_breaking", expire=120)
def get_breaking_news(
    limit: int = Query(10, ge=1, le=20),
    db: Session = Depends(get_db)
):
    """Son dakika haberlerini getir"""
    news = db.query(models.News).options(
        joinedload(models.News.author),
        joinedload(models.News.category)
    ).filter(
        models.News.is_published == True,
        models.News.is_breaking == True
    ).order_by(
        models.News.published_at.desc()
    ).limit(limit).all()
    return news

@router.get("/trending")
@cache(key_prefix="news_trending", expire=300)
def get_trending_news(
    limit: int = Query(10, ge=1, le=20),
    days: int = Query(7, ge=1, le=30),
    db: Session = Depends(get_db)
):
    """Trend haberleri getir"""
    from_date = datetime.now() - timedelta(days=days)
    news = db.query(models.News).options(
        joinedload(models.News.author),
        joinedload(models.News.category)
    ).filter(
        models.News.is_published == True,
        models.News.created_at >= from_date
    ).order_by(
        models.News.view_count.desc()
    ).limit(limit).all()
    return news

@router.get("/popular")
@cache(key_prefix="news_popular", expire=600)
def get_popular_news(
    limit: int = Query(10, ge=1, le=20),
    db: Session = Depends(get_db)
):
    """En çok okunan haberler"""
    news = db.query(models.News).options(
        joinedload(models.News.author),
        joinedload(models.News.category)
    ).filter(
        models.News.is_published == True
    ).order_by(
        models.News.view_count.desc()
    ).limit(limit).all()
    return news

@router.get("/{news_id}", response_model=NewsResponse)
@cache(key_prefix="news_detail", expire=300)
def get_news_detail(
    news_id: int,
    db: Session = Depends(get_db),
    current_user: Optional[models.User] = Depends(auth.get_current_user_optional)
):
    """Haber detaylarını getir"""
    news = db.query(models.News).options(
        joinedload(models.News.author),
        joinedload(models.News.category)
    ).filter(models.News.id == news_id).first()
    
    if not news:
        raise HTTPException(status_code=404, detail="Haber bulunamadı")
    
    if news.is_premium and (not current_user or not current_user.is_subscribed):
        raise HTTPException(status_code=403, detail="Bu haber premium, abone olmalısınız")
    
    news.view_count += 1
    db.commit()
    return news

@router.put("/{news_id}", response_model=NewsResponse)
def update_news(
    news_id: int,
    news_update: NewsUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Haber güncelle"""
    news = db.query(models.News).filter(models.News.id == news_id).first()
    if not news:
        raise HTTPException(status_code=404, detail="Haber bulunamadı")
    
    if news.author_id != current_user.id and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Bu haberi düzenleme yetkiniz yok")
    
    update_data = news_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(news, field, value)
    
    db.commit()
    db.refresh(news)
    
    invalidate_cache("news_list*")
    invalidate_cache(f"news_detail_{news_id}")
    return news

@router.delete("/{news_id}")
def delete_news(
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
    
    invalidate_cache("news_list*")
    invalidate_cache(f"news_detail_{news_id}")
    return {"message": "Haber silindi"}

# ============================================
# 💬 HABER YORUMLARI
# ============================================

@router.post("/{news_id}/comments", response_model=CommentResponse)
def add_comment(
    news_id: int,
    comment: CommentCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    news = db.query(models.News).filter(models.News.id == news_id).first()
    if not news:
        raise HTTPException(status_code=404, detail="Haber bulunamadı")
    
    db_comment = models.Comment(
        content=comment.content,
        user_id=current_user.id,
        news_id=news_id,
        parent_id=comment.parent_id
    )
    db.add(db_comment)
    db.commit()
    db.refresh(db_comment)
    return db_comment

@router.get("/{news_id}/comments", response_model=List[CommentResponse])
@cache(key_prefix="news_comments", expire=60)
def get_comments(
    news_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db)
):
    comments = db.query(models.Comment).options(
        joinedload(models.Comment.user)
    ).filter(
        models.Comment.news_id == news_id,
        models.Comment.parent_id.is_(None)
    ).order_by(
        models.Comment.created_at.desc()
    ).offset(skip).limit(limit).all()
    return comments

@router.delete("/comments/{comment_id}")
def delete_comment(
    comment_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin yetkisi gerekli")
    
    comment = db.query(models.Comment).filter(models.Comment.id == comment_id).first()
    if not comment:
        raise HTTPException(status_code=404, detail="Yorum bulunamadı")
    
    db.delete(comment)
    db.commit()
    invalidate_cache("news_comments*")
    return {"message": "Yorum silindi"}
