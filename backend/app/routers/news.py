from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app import models, auth
from app.schemas import (
    NewsCategoryResponse, NewsCategoryCreate,
    NewsCreate, NewsResponse, NewsUpdate,
    CommentCreate, CommentResponse
)
from app.database import get_db

router = APIRouter(prefix="/api/news", tags=["news"])

# ========== HABER KATEGORİLERİ ==========
@router.get("/categories", response_model=List[NewsCategoryResponse])
def get_categories(db: Session = Depends(get_db)):
    return db.query(models.NewsCategory).all()

@router.post("/categories", response_model=NewsCategoryResponse)
def create_category(
    category: NewsCategoryCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Sadece admin kategori oluşturabilir")
    
    db_category = models.NewsCategory(**category.model_dump())
    db.add(db_category)
    db.commit()
    db.refresh(db_category)
    return db_category

# ========== HABERLER ==========
@router.post("/", response_model=NewsResponse)
def create_news(
    news: NewsCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Sadece admin haber ekleyebilir")
    
    db_news = models.News(**news.model_dump(), author_id=current_user.id)
    db.add(db_news)
    db.commit()
    db.refresh(db_news)
    return db_news

@router.get("/", response_model=List[NewsResponse])
def get_news(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    category_id: Optional[int] = Query(None),
    only_published: bool = Query(True),
    db: Session = Depends(get_db),
    current_user: Optional[models.User] = Depends(auth.get_current_user_optional)
):
    query = db.query(models.News)
    
    if only_published:
        query = query.filter(models.News.is_published == True)
    
    if category_id:
        query = query.filter(models.News.category_id == category_id)
    
    if not current_user or not current_user.is_subscribed:
        query = query.filter(models.News.is_premium == False)
    
    return query.order_by(models.News.created_at.desc()).offset(skip).limit(limit).all()

@router.get("/{news_id}", response_model=NewsResponse)
def get_news_detail(
    news_id: int,
    db: Session = Depends(get_db),
    current_user: Optional[models.User] = Depends(auth.get_current_user_optional)
):
    news = db.query(models.News).filter(models.News.id == news_id).first()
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
    
    # Sadece yazar veya admin düzenleyebilir
    if news.author_id != current_user.id and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Bu haberi düzenleme yetkiniz yok")
    
    update_data = news_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(news, field, value)
    
    db.commit()
    db.refresh(news)
    return news

@router.patch("/{news_id}", response_model=NewsResponse)
def patch_news(
    news_id: int,
    news_update: NewsUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Haber kısmi güncelle"""
    return update_news(news_id, news_update, db, current_user)

@router.delete("/{news_id}")
def delete_news(
    news_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    news = db.query(models.News).filter(models.News.id == news_id).first()
    if not news:
        raise HTTPException(status_code=404, detail="Haber bulunamadı")
    
    if news.author_id != current_user.id and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Bu haberi silme yetkiniz yok")
    
    db.delete(news)
    db.commit()
    return {"message": "Haber silindi"}

# ========== HABER YAYINLAMA ==========
@router.post("/{news_id}/publish")
def publish_news(
    news_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Haberi yayınla/yayından kaldır"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin yetkisi gerekli")
    
    news = db.query(models.News).filter(models.News.id == news_id).first()
    if not news:
        raise HTTPException(status_code=404, detail="Haber bulunamadı")
    
    news.is_published = not news.is_published
    db.commit()
    
    return {
        "message": f"Haber {'yayınlandı' if news.is_published else 'yayından kaldırıldı'}",
        "is_published": news.is_published,
        "news_id": news_id
    }

# ========== HABER YORUMLARI ==========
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
def get_comments(
    news_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db)
):
    return db.query(models.Comment).filter(
        models.Comment.news_id == news_id,
        models.Comment.parent_id.is_(None)
    ).order_by(models.Comment.created_at.desc()).offset(skip).limit(limit).all()

# ========== DOSYA YÜKLEME ==========
from fastapi import File, UploadFile
import os
import shutil
from datetime import datetime
import uuid

UPLOAD_DIR = "uploads/images"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/upload-image")
async def upload_image(
    file: UploadFile = File(...),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Resim dosyası yükle"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin yetkisi gerekli")
    
    # Dosya uzantısını kontrol et
    allowed_extensions = ["jpg", "jpeg", "png", "gif", "webp"]
    file_extension = file.filename.split(".")[-1].lower()
    
    if file_extension not in allowed_extensions:
        raise HTTPException(status_code=400, detail="Geçersiz dosya formatı")
    
    # Benzersiz dosya adı oluştur
    unique_id = str(uuid.uuid4())[:8]
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{timestamp}_{unique_id}.{file_extension}"
    
    # Dosyayı kaydet
    file_path = os.path.join(UPLOAD_DIR, filename)
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # URL oluştur
    image_url = f"/uploads/images/{filename}"
    
    return {"image_url": image_url, "filename": filename}

# ========== YORUM SİLME (Admin) ==========
@router.delete("/comments/{comment_id}")
def delete_comment(
    comment_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Yorum sil (Sadece admin)"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin yetkisi gerekli")
    
    comment = db.query(models.Comment).filter(models.Comment.id == comment_id).first()
    if not comment:
        raise HTTPException(status_code=404, detail="Yorum bulunamadı")
    
    # Alt yorumları varsa onları da sil
    db.query(models.Comment).filter(models.Comment.parent_id == comment_id).delete()
    
    db.delete(comment)
    db.commit()
    
    return {"message": "Yorum silindi"}
