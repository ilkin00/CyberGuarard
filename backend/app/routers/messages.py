from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from typing import List, Dict
from app import models, auth
from app.schemas import MessageCreate, MessageResponse, ConversationResponse
from app.database import get_db

router = APIRouter(prefix="/api/messages", tags=["messages"])

class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[int, WebSocket] = {}

    async def connect(self, user_id: int, websocket: WebSocket):
        await websocket.accept()
        self.active_connections[user_id] = websocket

    def disconnect(self, user_id: int):
        if user_id in self.active_connections:
            del self.active_connections[user_id]

    async def send_message(self, message: dict, receiver_id: int):
        if receiver_id in self.active_connections:
            await self.active_connections[receiver_id].send_json(message)

manager = ConnectionManager()

@router.post("/", response_model=MessageResponse)
def send_message(
    message: MessageCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    db_message = models.Message(
        content=message.content,
        sender_id=current_user.id,
        receiver_id=message.receiver_id
    )
    db.add(db_message)
    db.commit()
    db.refresh(db_message)
    return db_message

@router.get("/", response_model=List[MessageResponse])
def get_messages(
    user_id: int,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    messages = db.query(models.Message).filter(
        ((models.Message.sender_id == current_user.id) & (models.Message.receiver_id == user_id)) |
        ((models.Message.sender_id == user_id) & (models.Message.receiver_id == current_user.id))
    ).order_by(models.Message.created_at.desc()).offset(skip).limit(limit).all()
    return messages

@router.get("/conversations", response_model=List[ConversationResponse])
def get_conversations(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    users = db.query(models.User).join(
        models.Message,
        (models.Message.sender_id == models.User.id) | (models.Message.receiver_id == models.User.id)
    ).filter(
        (models.Message.sender_id == current_user.id) | (models.Message.receiver_id == current_user.id)
    ).distinct().all()
    
    result = []
    for user in users:
        if user.id == current_user.id:
            continue
        last_message = db.query(models.Message).filter(
            ((models.Message.sender_id == current_user.id) & (models.Message.receiver_id == user.id)) |
            ((models.Message.sender_id == user.id) & (models.Message.receiver_id == current_user.id))
        ).order_by(models.Message.created_at.desc()).first()
        
        result.append(ConversationResponse(user=user, last_message=last_message))
    
    return result

@router.websocket("/ws/{user_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    user_id: int,
    db: Session = Depends(get_db)
):
    await manager.connect(user_id, websocket)
    try:
        while True:
            data = await websocket.receive_json()
            
            db_message = models.Message(
                content=data["content"],
                sender_id=user_id,
                receiver_id=data["receiver_id"]
            )
            db.add(db_message)
            db.commit()
            db.refresh(db_message)
            
            await manager.send_message({
                "id": db_message.id,
                "content": db_message.content,
                "sender_id": db_message.sender_id,
                "created_at": db_message.created_at.isoformat()
            }, data["receiver_id"])
            
            await websocket.send_json({"status": "sent", "message_id": db_message.id})
            
    except WebSocketDisconnect:
        manager.disconnect(user_id)
