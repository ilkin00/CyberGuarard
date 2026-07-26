from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app import models, auth
from app.schemas import (
    ForumCategoryResponse, ForumPostCreate, ForumPostResponse,
    ForumReplyCreate, ForumReplyResponse
)
from app.database import get_db

router = APIRouter(prefix="/api/forum", tags=["forum"])

@router.get("/categories", response_model=List[ForumCategoryResponse])
def get_categories(db: Session = Depends(get_db)):
    return db.query(models.ForumCategory).all()

@router.post("/posts", response_model=ForumPostResponse)
def create_post(
    post: ForumPostCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    db_post = models.ForumPost(**post.model_dump(), author_id=current_user.id)
    db.add(db_post)
    db.commit()
    db.refresh(db_post)
    return db_post

@router.get("/posts", response_model=List[ForumPostResponse])
def get_posts(
    skip: int = 0,
    limit: int = 20,
    category_id: int = None,
    db: Session = Depends(get_db)
):
    query = db.query(models.ForumPost)
    if category_id:
        query = query.filter(models.ForumPost.category_id == category_id)
    return query.order_by(models.ForumPost.created_at.desc()).offset(skip).limit(limit).all()

@router.get("/posts/{post_id}", response_model=ForumPostResponse)
def get_post(post_id: int, db: Session = Depends(get_db)):
    post = db.query(models.ForumPost).filter(models.ForumPost.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Gönderi bulunamadı")
    post.view_count += 1
    db.commit()
    return post

@router.post("/posts/{post_id}/replies", response_model=ForumReplyResponse)
def add_reply(
    post_id: int,
    reply: ForumReplyCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    post = db.query(models.ForumPost).filter(models.ForumPost.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Gönderi bulunamadı")
    
    db_reply = models.ForumReply(
        content=reply.content,
        author_id=current_user.id,
        post_id=post_id
    )
    db.add(db_reply)
    db.commit()
    db.refresh(db_reply)
    return db_reply

@router.get("/posts/{post_id}/replies", response_model=List[ForumReplyResponse])
def get_replies(post_id: int, db: Session = Depends(get_db)):
    return db.query(models.ForumReply).filter(
        models.ForumReply.post_id == post_id
    ).order_by(models.ForumReply.created_at).all()
