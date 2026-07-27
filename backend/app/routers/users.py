from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app import models, auth
from app.schemas import UserCreate, UserLogin, UserResponse, Token
from app.database import get_db

router = APIRouter(prefix="/api/users", tags=["users"])

# ============================================
# 👤 KULLANICI KAYIT VE GİRİŞ
# ============================================

@router.post("/register", response_model=UserResponse)
def register(user: UserCreate, db: Session = Depends(get_db)):
    # Kullanıcı adı kontrolü
    db_user = db.query(models.User).filter(models.User.username == user.username).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Bu kullanıcı adı zaten kullanılıyor")
    
    # Email kontrolü
    db_user = db.query(models.User).filter(models.User.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Bu email zaten kullanılıyor")
    
    # Kullanıcı oluştur
    hashed_password = auth.get_password_hash(user.password)
    db_user = models.User(
        username=user.username,
        email=user.email,
        full_name=user.full_name,
        hashed_password=hashed_password
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    # Cüzdan oluştur
    wallet = models.Wallet(user_id=db_user.id, balance=0.0)
    db.add(wallet)
    db.commit()
    
    return db_user

@router.post("/login", response_model=Token)
def login(user: UserLogin, db: Session = Depends(get_db)):
    db_user = auth.authenticate_user(db, user.username, user.password)
    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Geçersiz kullanıcı adı veya şifre",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = auth.create_access_token(data={"sub": db_user.username})
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/me", response_model=UserResponse)
def get_current_user(current_user: models.User = Depends(auth.get_current_user)):
    return current_user

@router.get("/{user_id}", response_model=UserResponse)
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Kullanıcı bulunamadı")
    return user

# ============================================
# 🔍 KULLANICI ARAMA
# ============================================

@router.get("/search", response_model=List[UserResponse])
def search_users(
    q: str,
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """
    Kullanıcı ara (username, email, full_name ile)
    Mesajlaşma ve arkadaş ekleme için kullanıcı bulma
    """
    search_pattern = f"%{q}%"
    
    users = db.query(models.User).filter(
        (models.User.username.ilike(search_pattern)) |
        (models.User.email.ilike(search_pattern)) |
        (models.User.full_name.ilike(search_pattern))
    ).filter(
        models.User.id != current_user.id  # Kendini gösterme
    ).limit(limit).all()
    
    return users

# ============================================
# 🤝 TAKİPLEŞME / ARKADAŞLIK SİSTEMİ
# ============================================

@router.post("/friends/request/{user_id}")
def send_friend_request(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """
    Arkadaşlık isteği gönder
    """
    # Kendine istek atma
    if user_id == current_user.id:
        raise HTTPException(status_code=400, detail="Kendinize arkadaşlık isteği gönderemezsiniz")
    
    # Hedef kullanıcı var mı
    target_user = db.query(models.User).filter(models.User.id == user_id).first()
    if not target_user:
        raise HTTPException(status_code=404, detail="Kullanıcı bulunamadı")
    
    # Zaten arkadaş mı kontrol et
    existing = db.query(models.Friendship).filter(
        ((models.Friendship.user_id == current_user.id) & (models.Friendship.friend_id == user_id)) |
        ((models.Friendship.user_id == user_id) & (models.Friendship.friend_id == current_user.id))
    ).first()
    
    if existing:
        if existing.status == "accepted":
            raise HTTPException(status_code=400, detail="Zaten arkadaşsınız")
        elif existing.status == "pending":
            raise HTTPException(status_code=400, detail="Zaten bekleyen bir istek var")
        elif existing.status == "blocked":
            raise HTTPException(status_code=400, detail="Bu kullanıcı tarafından engellenmişsiniz")
    
    # Arkadaşlık isteği oluştur
    friendship = models.Friendship(
        user_id=current_user.id,
        friend_id=user_id,
        status="pending"
    )
    db.add(friendship)
    db.commit()
    
    return {
        "message": "Arkadaşlık isteği gönderildi",
        "user_id": user_id,
        "username": target_user.username,
        "status": "pending"
    }

@router.put("/friends/accept/{user_id}")
def accept_friend_request(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """
    Arkadaşlık isteğini kabul et
    """
    # Gelen isteği bul
    friendship = db.query(models.Friendship).filter(
        models.Friendship.user_id == user_id,
        models.Friendship.friend_id == current_user.id,
        models.Friendship.status == "pending"
    ).first()
    
    if not friendship:
        raise HTTPException(status_code=404, detail="Bekleyen arkadaşlık isteği bulunamadı")
    
    friendship.status = "accepted"
    db.commit()
    
    return {
        "message": "Arkadaşlık isteği kabul edildi",
        "user_id": user_id,
        "status": "accepted"
    }

@router.put("/friends/reject/{user_id}")
def reject_friend_request(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """
    Arkadaşlık isteğini reddet
    """
    friendship = db.query(models.Friendship).filter(
        models.Friendship.user_id == user_id,
        models.Friendship.friend_id == current_user.id,
        models.Friendship.status == "pending"
    ).first()
    
    if not friendship:
        raise HTTPException(status_code=404, detail="Bekleyen arkadaşlık isteği bulunamadı")
    
    friendship.status = "rejected"
    db.commit()
    
    return {
        "message": "Arkadaşlık isteği reddedildi",
        "user_id": user_id,
        "status": "rejected"
    }

@router.delete("/friends/{user_id}")
def remove_friend(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """
    Arkadaşlığı kaldır
    """
    friendship = db.query(models.Friendship).filter(
        ((models.Friendship.user_id == current_user.id) & (models.Friendship.friend_id == user_id)) |
        ((models.Friendship.user_id == user_id) & (models.Friendship.friend_id == current_user.id))
    ).first()
    
    if not friendship:
        raise HTTPException(status_code=404, detail="Arkadaşlık bulunamadı")
    
    db.delete(friendship)
    db.commit()
    
    return {
        "message": "Arkadaşlık kaldırıldı",
        "user_id": user_id
    }

@router.get("/friends")
def get_friends(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """
    Arkadaş listesini getir
    """
    friendships = db.query(models.Friendship).filter(
        ((models.Friendship.user_id == current_user.id) | (models.Friendship.friend_id == current_user.id)) &
        (models.Friendship.status == "accepted")
    ).all()
    
    friend_ids = []
    for f in friendships:
        if f.user_id == current_user.id:
            friend_ids.append(f.friend_id)
        else:
            friend_ids.append(f.user_id)
    
    friends = db.query(models.User).filter(models.User.id.in_(friend_ids)).all()
    
    return {
        "total": len(friends),
        "friends": [
            {
                "id": f.id,
                "username": f.username,
                "email": f.email,
                "full_name": f.full_name,
                "avatar": f.avatar,
                "is_subscribed": f.is_subscribed
            }
            for f in friends
        ]
    }

@router.get("/friends/requests")
def get_friend_requests(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """
    Gelen arkadaşlık isteklerini getir
    """
    requests = db.query(models.Friendship).filter(
        models.Friendship.friend_id == current_user.id,
        models.Friendship.status == "pending"
    ).all()
    
    user_ids = [r.user_id for r in requests]
    users = db.query(models.User).filter(models.User.id.in_(user_ids)).all()
    
    return {
        "total": len(users),
        "requests": [
            {
                "id": u.id,
                "username": u.username,
                "email": u.email,
                "full_name": u.full_name,
                "avatar": u.avatar,
                "requested_at": next((r.created_at for r in requests if r.user_id == u.id), None)
            }
            for u in users
        ]
    }

@router.get("/friends/status/{user_id}")
def get_friend_status(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """
    Kullanıcı ile arkadaşlık durumunu kontrol et
    """
    friendship = db.query(models.Friendship).filter(
        ((models.Friendship.user_id == current_user.id) & (models.Friendship.friend_id == user_id)) |
        ((models.Friendship.user_id == user_id) & (models.Friendship.friend_id == current_user.id))
    ).first()
    
    if not friendship:
        return {"status": "none", "user_id": user_id}
    
    return {
        "status": friendship.status,
        "user_id": user_id
    }

@router.post("/friends/block/{user_id}")
def block_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """
    Kullanıcıyı engelle
    """
    if user_id == current_user.id:
        raise HTTPException(status_code=400, detail="Kendinizi engelleyemezsiniz")
    
    target_user = db.query(models.User).filter(models.User.id == user_id).first()
    if not target_user:
        raise HTTPException(status_code=404, detail="Kullanıcı bulunamadı")
    
    # Mevcut arkadaşlığı bul veya oluştur
    friendship = db.query(models.Friendship).filter(
        ((models.Friendship.user_id == current_user.id) & (models.Friendship.friend_id == user_id)) |
        ((models.Friendship.user_id == user_id) & (models.Friendship.friend_id == current_user.id))
    ).first()
    
    if friendship:
        friendship.status = "blocked"
    else:
        friendship = models.Friendship(
            user_id=current_user.id,
            friend_id=user_id,
            status="blocked"
        )
        db.add(friendship)
    
    db.commit()
    
    return {
        "message": "Kullanıcı engellendi",
        "user_id": user_id
    }

@router.post("/friends/unblock/{user_id}")
def unblock_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """
    Kullanıcı engelini kaldır
    """
    friendship = db.query(models.Friendship).filter(
        ((models.Friendship.user_id == current_user.id) & (models.Friendship.friend_id == user_id)) |
        ((models.Friendship.user_id == user_id) & (models.Friendship.friend_id == current_user.id))
    ).first()
    
    if not friendship or friendship.status != "blocked":
        raise HTTPException(status_code=404, detail="Engellenmiş kullanıcı bulunamadı")
    
    db.delete(friendship)
    db.commit()
    
    return {
        "message": "Engel kaldırıldı",
        "user_id": user_id
    }
