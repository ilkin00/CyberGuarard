from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, and_, or_
from typing import List, Optional
from datetime import datetime, timedelta
from app import models, auth
from app.database import get_db
from app.utils.cache import cache, invalidate_cache
from app.schemas import (
    UserResponse, UserCreate, UserLogin, Token,
    NewsResponse, ForumPostResponse, CommentResponse
)

router = APIRouter(prefix="/api/social", tags=["social"])

# ============================================
# 🤝 TAKİP SİSTEMİ
# ============================================

@router.post("/follow/{user_id}")
def follow_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Kullanıcıyı takip et"""
    if user_id == current_user.id:
        raise HTTPException(status_code=400, detail="Kendinizi takip edemezsiniz")
    
    target = db.query(models.User).filter(models.User.id == user_id).first()
    if not target:
        raise HTTPException(status_code=404, detail="Kullanıcı bulunamadı")
    
    # Zaten takip ediyor mu?
    existing = db.query(models.Follow).filter(
        models.Follow.follower_id == current_user.id,
        models.Follow.followed_id == user_id
    ).first()
    
    if existing:
        raise HTTPException(status_code=400, detail="Bu kullanıcıyı zaten takip ediyorsunuz")
    
    follow = models.Follow(
        follower_id=current_user.id,
        followed_id=user_id
    )
    db.add(follow)
    db.commit()
    
    return {
        "message": f"{target.username} takip ediliyor",
        "follower_id": current_user.id,
        "followed_id": user_id
    }

@router.delete("/unfollow/{user_id}")
def unfollow_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Takibi bırak"""
    follow = db.query(models.Follow).filter(
        models.Follow.follower_id == current_user.id,
        models.Follow.followed_id == user_id
    ).first()
    
    if not follow:
        raise HTTPException(status_code=404, detail="Bu kullanıcıyı takip etmiyorsunuz")
    
    db.delete(follow)
    db.commit()
    
    return {"message": "Takip bırakıldı"}

@router.get("/followers")
def get_followers(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Takipçi listesi"""
    followers = db.query(models.Follow).filter(
        models.Follow.followed_id == current_user.id
    ).all()
    
    user_ids = [f.follower_id for f in followers]
    users = db.query(models.User).filter(models.User.id.in_(user_ids)).all()
    
    return {
        "total": len(users),
        "followers": [
            {
                "id": u.id,
                "username": u.username,
                "full_name": u.full_name,
                "avatar": u.avatar,
                "bio": u.bio
            }
            for u in users
        ]
    }

@router.get("/following")
def get_following(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Takip edilenler listesi"""
    following = db.query(models.Follow).filter(
        models.Follow.follower_id == current_user.id
    ).all()
    
    user_ids = [f.followed_id for f in following]
    users = db.query(models.User).filter(models.User.id.in_(user_ids)).all()
    
    return {
        "total": len(users),
        "following": [
            {
                "id": u.id,
                "username": u.username,
                "full_name": u.full_name,
                "avatar": u.avatar,
                "bio": u.bio
            }
            for u in users
        ]
    }

@router.get("/follow-status/{user_id}")
def get_follow_status(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Takip durumunu kontrol et"""
    is_following = db.query(models.Follow).filter(
        models.Follow.follower_id == current_user.id,
        models.Follow.followed_id == user_id
    ).first() is not None
    
    is_follower = db.query(models.Follow).filter(
        models.Follow.follower_id == user_id,
        models.Follow.followed_id == current_user.id
    ).first() is not None
    
    return {
        "user_id": user_id,
        "is_following": is_following,
        "is_follower": is_follower
    }

# ============================================
# 📱 KULLANICI PROFİLİ
# ============================================

@router.get("/profile/{user_id}")
def get_user_profile(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Kullanıcı profilini getir (Gizlilik ayarlarına göre)"""
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Kullanıcı bulunamadı")
    
    # Gizlilik kontrolü
    can_view = False
    
    if user_id == current_user.id:
        can_view = True  # Kendi profili
    elif user.profile_privacy == models.PrivacyLevel.PUBLIC:
        can_view = True
    elif user.profile_privacy == models.PrivacyLevel.FOLLOWERS:
        # Takipçi mi?
        is_follower = db.query(models.Follow).filter(
            models.Follow.follower_id == current_user.id,
            models.Follow.followed_id == user_id
        ).first() is not None
        can_view = is_follower
    else:  # PRIVATE
        can_view = False
    
    # Takip eden/edilen sayıları
    followers_count = db.query(models.Follow).filter(models.Follow.followed_id == user_id).count()
    following_count = db.query(models.Follow).filter(models.Follow.follower_id == user_id).count()
    
    profile_data = {
        "id": user.id,
        "username": user.username,
        "full_name": user.full_name,
        "avatar": user.avatar,
        "bio": user.bio,
        "location": user.location,
        "website": user.website,
        "is_verified": user.is_verified,
        "is_subscribed": user.is_subscribed,
        "created_at": user.created_at,
        "followers_count": followers_count,
        "following_count": following_count,
        "can_view": can_view,
        "is_online": user.is_online,
        "last_seen": user.last_seen
    }
    
    # Görüntüleme izni varsa detayları da göster
    if can_view:
        profile_data.update({
            "email": user.email if user.email_privacy == models.PrivacyLevel.PUBLIC or user_id == current_user.id else None,
            "profile_privacy": user.profile_privacy,
            "email_privacy": user.email_privacy
        })
    
    return profile_data

@router.put("/profile")
def update_profile(
    profile_data: dict,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Kullanıcı profilini güncelle"""
    allowed_fields = [
        "full_name", "bio", "location", "website", "avatar",
        "profile_privacy", "email_privacy"
    ]
    
    for field in allowed_fields:
        if field in profile_data:
            setattr(current_user, field, profile_data[field])
    
    db.commit()
    db.refresh(current_user)
    
    return {
        "message": "Profil güncellendi",
        "user": {
            "id": current_user.id,
            "username": current_user.username,
            "full_name": current_user.full_name,
            "bio": current_user.bio,
            "location": current_user.location,
            "website": current_user.website,
            "avatar": current_user.avatar,
            "profile_privacy": current_user.profile_privacy
        }
    }

@router.post("/profile/online")
def set_online_status(
    is_online: bool,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Çevrimiçi durumunu güncelle"""
    current_user.is_online = is_online
    if is_online:
        current_user.last_seen = datetime.now()
    db.commit()
    
    return {"is_online": current_user.is_online, "last_seen": current_user.last_seen}

# ============================================
# 📨 MESAJLAŞMA (Takip edilenlerle)
# ============================================

@router.get("/messages/contacts")
def get_message_contacts(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Mesajlaşılacak kişiler (Takip edilenler + Arkadaşlar)"""
    # Takip edilenler
    following = db.query(models.Follow).filter(
        models.Follow.follower_id == current_user.id
    ).all()
    following_ids = [f.followed_id for f in following]
    
    # Arkadaşlar
    friendships = db.query(models.Friendship).filter(
        ((models.Friendship.user_id == current_user.id) | 
         (models.Friendship.friend_id == current_user.id)) &
        (models.Friendship.status == "accepted")
    ).all()
    
    friend_ids = []
    for f in friendships:
        if f.user_id == current_user.id:
            friend_ids.append(f.friend_id)
        else:
            friend_ids.append(f.user_id)
    
    # Birleştir (unique)
    contact_ids = list(set(following_ids + friend_ids))
    
    contacts = db.query(models.User).filter(models.User.id.in_(contact_ids)).all()
    
    return {
        "total": len(contacts),
        "contacts": [
            {
                "id": u.id,
                "username": u.username,
                "full_name": u.full_name,
                "avatar": u.avatar,
                "is_online": u.is_online,
                "last_seen": u.last_seen
            }
            for u in contacts
        ]
    }

# ============================================
# 📰 TAKİP EDİLENLERİN FORUM PAYLAŞIMLARI
# ============================================

@router.get("/feed")
def get_feed(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=50),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Takip edilen kullanıcıların forum paylaşımları (Feed)"""
    # Takip edilenler
    following = db.query(models.Follow).filter(
        models.Follow.follower_id == current_user.id
    ).all()
    following_ids = [f.followed_id for f in following]
    
    # Takip edilenlerin paylaşımları
    posts = db.query(models.ForumPost).options(
        joinedload(models.ForumPost.author),
        joinedload(models.ForumPost.category)
    ).filter(
        models.ForumPost.author_id.in_(following_ids)
    ).order_by(
        models.ForumPost.created_at.desc()
    ).offset(skip).limit(limit).all()
    
    return {
        "total": len(posts),
        "posts": [
            {
                "id": p.id,
                "title": p.title,
                "content": p.content[:200] + "..." if len(p.content) > 200 else p.content,
                "view_count": p.view_count,
                "like_count": p.like_count,
                "is_pinned": p.is_pinned,
                "created_at": p.created_at,
                "author": {
                    "id": p.author.id,
                    "username": p.author.username,
                    "full_name": p.author.full_name,
                    "avatar": p.author.avatar
                } if p.author else None,
                "category": p.category.name if p.category else None
            }
            for p in posts
        ]
    }

# ============================================
# 🔔 BİLDİRİMLER
# ============================================

@router.get("/notifications")
def get_notifications(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Bildirimleri getir"""
    notifications = db.query(models.Notification).filter(
        models.Notification.user_id == current_user.id
    ).order_by(
        models.Notification.created_at.desc()
    ).offset(skip).limit(limit).all()
    
    return {
        "total": len(notifications),
        "unread_count": db.query(models.Notification).filter(
            models.Notification.user_id == current_user.id,
            models.Notification.is_read == False
        ).count(),
        "notifications": [
            {
                "id": n.id,
                "type": n.type,
                "title": n.title,
                "message": n.message,
                "data": n.data,
                "is_read": n.is_read,
                "created_at": n.created_at
            }
            for n in notifications
        ]
    }

@router.put("/notifications/read/{notification_id}")
def mark_notification_read(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Bildirimi okundu işaretle"""
    notification = db.query(models.Notification).filter(
        models.Notification.id == notification_id,
        models.Notification.user_id == current_user.id
    ).first()
    
    if not notification:
        raise HTTPException(status_code=404, detail="Bildirim bulunamadı")
    
    notification.is_read = True
    db.commit()
    
    return {"message": "Bildirim okundu"}

@router.put("/notifications/read-all")
def mark_all_notifications_read(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Tüm bildirimleri okundu işaretle"""
    db.query(models.Notification).filter(
        models.Notification.user_id == current_user.id,
        models.Notification.is_read == False
    ).update({"is_read": True})
    db.commit()
    
    return {"message": "Tüm bildirimler okundu"}

# ============================================
# 📊 KULLANICI İSTATİSTİKLERİ
# ============================================

@router.get("/stats/{user_id}")
def get_user_stats(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Kullanıcı istatistikleri"""
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Kullanıcı bulunamadı")
    
    # Takipçi sayısı
    followers_count = db.query(models.Follow).filter(models.Follow.followed_id == user_id).count()
    following_count = db.query(models.Follow).filter(models.Follow.follower_id == user_id).count()
    
    # Forum paylaşımları
    forum_posts_count = db.query(models.ForumPost).filter(models.ForumPost.author_id == user_id).count()
    forum_replies_count = db.query(models.ForumReply).filter(models.ForumReply.author_id == user_id).count()
    
    # Haber yorumları
    comments_count = db.query(models.Comment).filter(models.Comment.user_id == user_id).count()
    
    # Toplam beğeniler
    likes_count = (
        db.query(func.sum(models.ForumPost.like_count)).filter(
            models.ForumPost.author_id == user_id
        ).scalar() or 0
    )
    
    return {
        "user_id": user_id,
        "username": user.username,
        "followers_count": followers_count,
        "following_count": following_count,
        "forum_posts_count": forum_posts_count,
        "forum_replies_count": forum_replies_count,
        "comments_count": comments_count,
        "total_likes": int(likes_count),
        "joined_at": user.created_at
    }
