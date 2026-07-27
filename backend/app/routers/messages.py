from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect, Query
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, or_, and_
from typing import List, Optional
from datetime import datetime, timedelta
from app import models, auth
from app.schemas import MessageCreate, MessageResponse, ConversationResponse
from app.database import get_db
from app.utils.cache import cache, invalidate_cache

router = APIRouter(prefix="/api/messages", tags=["messages"])

# ============================================
# 📦 WEBSOCKET CONNECTION MANAGER
# ============================================

class ConnectionManager:
    def __init__(self):
        self.active_connections: dict[int, WebSocket] = {}
        self.user_status: dict[int, str] = {}

    async def connect(self, user_id: int, websocket: WebSocket):
        await websocket.accept()
        self.active_connections[user_id] = websocket
        self.user_status[user_id] = "online"
        await self.broadcast_status(user_id, "online")

    def disconnect(self, user_id: int):
        if user_id in self.active_connections:
            del self.active_connections[user_id]
        self.user_status[user_id] = "offline"
        
    async def broadcast_status(self, user_id: int, status: str):
        for conn_id, connection in self.active_connections.items():
            if conn_id != user_id:
                try:
                    await connection.send_json({
                        "type": "status",
                        "user_id": user_id,
                        "status": status
                    })
                except:
                    pass

    async def send_message(self, message: dict, receiver_id: int):
        if receiver_id in self.active_connections:
            try:
                await self.active_connections[receiver_id].send_json({
                    "type": "message",
                    "data": message
                })
                return True
            except:
                return False
        return False

    async def send_typing(self, sender_id: int, receiver_id: int, is_typing: bool):
        if receiver_id in self.active_connections:
            try:
                await self.active_connections[receiver_id].send_json({
                    "type": "typing",
                    "user_id": sender_id,
                    "is_typing": is_typing
                })
            except:
                pass

    async def send_read_receipt(self, message_id: int, sender_id: int, receiver_id: int):
        if sender_id in self.active_connections:
            try:
                await self.active_connections[sender_id].send_json({
                    "type": "read",
                    "message_id": message_id,
                    "user_id": receiver_id
                })
            except:
                pass

manager = ConnectionManager()

# ============================================
# 📨 MESAJ İŞLEMLERİ
# ============================================

@router.post("/", response_model=MessageResponse)
async def send_message(
    message: MessageCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Mesaj gönder"""
    receiver = db.query(models.User).filter(models.User.id == message.receiver_id).first()
    if not receiver:
        raise HTTPException(status_code=404, detail="Alıcı bulunamadı")
    
    if message.receiver_id == current_user.id:
        raise HTTPException(status_code=400, detail="Kendinize mesaj gönderemezsiniz")
    
    blocked = db.query(models.Friendship).filter(
        ((models.Friendship.user_id == current_user.id) & (models.Friendship.friend_id == message.receiver_id)) |
        ((models.Friendship.user_id == message.receiver_id) & (models.Friendship.friend_id == current_user.id)),
        models.Friendship.status == "blocked"
    ).first()
    
    if blocked:
        raise HTTPException(status_code=403, detail="Bu kullanıcı ile mesajlaşamazsınız")
    
    db_message = models.Message(
        content=message.content,
        sender_id=current_user.id,
        receiver_id=message.receiver_id
    )
    db.add(db_message)
    db.commit()
    db.refresh(db_message)
    
    # WebSocket ile anlık ilet
    await manager.send_message({
        "id": db_message.id,
        "content": db_message.content,
        "sender_id": db_message.sender_id,
        "receiver_id": db_message.receiver_id,
        "created_at": db_message.created_at.isoformat(),
        "is_read": db_message.is_read
    }, message.receiver_id)
    
    return db_message

@router.get("/")
def get_messages(
    user_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    before: Optional[datetime] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """İki kullanıcı arasındaki mesajları getir"""
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Kullanıcı bulunamadı")
    
    query = db.query(models.Message).filter(
        ((models.Message.sender_id == current_user.id) & (models.Message.receiver_id == user_id)) |
        ((models.Message.sender_id == user_id) & (models.Message.receiver_id == current_user.id))
    )
    
    if before:
        query = query.filter(models.Message.created_at < before)
    
    messages = query.order_by(models.Message.created_at.desc()).offset(skip).limit(limit).all()
    messages.reverse()
    
    # Okunmamış mesajları okundu işaretle (async değil)
    unread = [m for m in messages if not m.is_read and m.receiver_id == current_user.id]
    for msg in unread:
        msg.is_read = True
        msg.read_at = datetime.now()
    
    if unread:
        db.commit()
    
    return messages

@router.get("/conversations")
def get_conversations(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Konuşma listesini getir"""
    # Son mesajlaşılan kullanıcıları getir
    conversations = db.query(
        models.User,
        func.count(models.Message.id).filter(
            models.Message.is_read == False,
            models.Message.receiver_id == current_user.id
        ).label("unread_count"),
        func.max(models.Message.created_at).label("last_message_time")
    ).join(
        models.Message,
        (models.Message.sender_id == models.User.id) | (models.Message.receiver_id == models.User.id)
    ).filter(
        models.User.id != current_user.id,
        (models.Message.sender_id == current_user.id) | (models.Message.receiver_id == current_user.id)
    ).group_by(
        models.User.id
    ).order_by(
        func.max(models.Message.created_at).desc()
    ).all()
    
    result = []
    for user, unread_count, last_time in conversations:
        last_message = db.query(models.Message).filter(
            ((models.Message.sender_id == current_user.id) & (models.Message.receiver_id == user.id)) |
            ((models.Message.sender_id == user.id) & (models.Message.receiver_id == current_user.id))
        ).order_by(models.Message.created_at.desc()).first()
        
        result.append({
            "user": {
                "id": user.id,
                "username": user.username,
                "full_name": user.full_name,
                "avatar": user.avatar,
                "is_online": user.is_online,
                "last_seen": user.last_seen
            },
            "last_message": last_message,
            "unread_count": unread_count,
            "last_message_time": last_time
        })
    
    return result

@router.get("/unread/count")
def get_unread_count(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Okunmamış mesaj sayısı"""
    count = db.query(models.Message).filter(
        models.Message.receiver_id == current_user.id,
        models.Message.is_read == False
    ).count()
    
    return {"unread_count": count}

@router.put("/read/{sender_id}")
def mark_messages_read(
    sender_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Bir kullanıcıdan gelen tüm mesajları okundu işaretle"""
    messages = db.query(models.Message).filter(
        models.Message.sender_id == sender_id,
        models.Message.receiver_id == current_user.id,
        models.Message.is_read == False
    ).all()
    
    for msg in messages:
        msg.is_read = True
        msg.read_at = datetime.now()
    
    db.commit()
    return {"message": f"{len(messages)} mesaj okundu"}

@router.delete("/{message_id}")
def delete_message(
    message_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Mesaj sil"""
    message = db.query(models.Message).filter(models.Message.id == message_id).first()
    if not message:
        raise HTTPException(status_code=404, detail="Mesaj bulunamadı")
    
    if message.sender_id != current_user.id and message.receiver_id != current_user.id:
        raise HTTPException(status_code=403, detail="Bu mesajı silme yetkiniz yok")
    
    db.delete(message)
    db.commit()
    
    return {"message": "Mesaj silindi"}

# ============================================
# 🔍 MESAJ ARAMA
# ============================================

@router.get("/search")
def search_messages(
    q: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=50),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Mesaj içinde ara"""
    messages = db.query(models.Message).filter(
        or_(
            models.Message.sender_id == current_user.id,
            models.Message.receiver_id == current_user.id
        ),
        models.Message.content.ilike(f"%{q}%")
    ).order_by(
        models.Message.created_at.desc()
    ).offset(skip).limit(limit).all()
    
    return messages

# ============================================
# 📎 MEDYA MESAJLAR
# ============================================

@router.post("/media")
async def send_media_message(
    media_data: dict,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Resim/video/dosya mesajı gönder"""
    receiver_id = media_data.get("receiver_id")
    media_type = media_data.get("media_type")
    media_url = media_data.get("media_url")
    
    if not all([receiver_id, media_type, media_url]):
        raise HTTPException(status_code=400, detail="Eksik veri")
    
    receiver = db.query(models.User).filter(models.User.id == receiver_id).first()
    if not receiver:
        raise HTTPException(status_code=404, detail="Alıcı bulunamadı")
    
    content = f"[{media_type}] {media_url}"
    
    db_message = models.Message(
        content=content,
        sender_id=current_user.id,
        receiver_id=receiver_id,
        is_read=False
    )
    db.add(db_message)
    db.commit()
    db.refresh(db_message)
    
    await manager.send_message({
        "id": db_message.id,
        "content": content,
        "media_type": media_type,
        "media_url": media_url,
        "sender_id": db_message.sender_id,
        "receiver_id": db_message.receiver_id,
        "created_at": db_message.created_at.isoformat(),
        "is_read": db_message.is_read
    }, receiver_id)
    
    return db_message

# ============================================
# 🔌 WEBSOCKET ENDPOINT
# ============================================

@router.websocket("/ws/{user_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    user_id: int,
    db: Session = Depends(get_db)
):
    """WebSocket bağlantısı"""
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        await websocket.close(code=1008, reason="Kullanıcı bulunamadı")
        return
    
    user.is_online = True
    user.last_seen = datetime.now()
    db.commit()
    
    await manager.connect(user_id, websocket)
    
    try:
        while True:
            data = await websocket.receive_json()
            message_type = data.get("type", "message")
            
            if message_type == "message":
                receiver_id = data.get("receiver_id")
                content = data.get("content")
                
                if not receiver_id or not content:
                    await websocket.send_json({
                        "type": "error",
                        "message": "Eksik veri"
                    })
                    continue
                
                receiver = db.query(models.User).filter(models.User.id == receiver_id).first()
                if not receiver:
                    await websocket.send_json({
                        "type": "error",
                        "message": "Alıcı bulunamadı"
                    })
                    continue
                
                db_message = models.Message(
                    content=content,
                    sender_id=user_id,
                    receiver_id=receiver_id,
                    is_read=False
                )
                db.add(db_message)
                db.commit()
                db.refresh(db_message)
                
                delivered = await manager.send_message({
                    "id": db_message.id,
                    "content": db_message.content,
                    "sender_id": db_message.sender_id,
                    "receiver_id": db_message.receiver_id,
                    "created_at": db_message.created_at.isoformat(),
                    "is_read": db_message.is_read
                }, receiver_id)
                
                await websocket.send_json({
                    "type": "sent",
                    "message_id": db_message.id,
                    "delivered": delivered,
                    "timestamp": db_message.created_at.isoformat()
                })
                
            elif message_type == "typing":
                receiver_id = data.get("receiver_id")
                is_typing = data.get("is_typing", True)
                if receiver_id:
                    await manager.send_typing(user_id, receiver_id, is_typing)
                    
            elif message_type == "read":
                message_id = data.get("message_id")
                if message_id:
                    msg = db.query(models.Message).filter(
                        models.Message.id == message_id,
                        models.Message.receiver_id == user_id
                    ).first()
                    if msg and not msg.is_read:
                        msg.is_read = True
                        msg.read_at = datetime.now()
                        db.commit()
                        await manager.send_read_receipt(
                            message_id, msg.sender_id, user_id
                        )
                        
            elif message_type == "status":
                status = data.get("status", "online")
                if status in ["online", "away", "offline"]:
                    user.is_online = status == "online"
                    user.last_seen = datetime.now()
                    db.commit()
                    if status != "offline":
                        manager.user_status[user_id] = status
                        await manager.broadcast_status(user_id, status)
                        
    except WebSocketDisconnect:
        manager.disconnect(user_id)
        user = db.query(models.User).filter(models.User.id == user_id).first()
        if user:
            user.is_online = False
            user.last_seen = datetime.now()
            db.commit()
            await manager.broadcast_status(user_id, "offline")
    except Exception as e:
        print(f"WebSocket hatası: {e}")
        manager.disconnect(user_id)
