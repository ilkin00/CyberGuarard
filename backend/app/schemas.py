from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional, List

# ========== KULLANICI ==========
class UserBase(BaseModel):
    username: str
    email: EmailStr
    full_name: str

class UserCreate(UserBase):
    password: str

class UserLogin(BaseModel):
    username: str
    password: str

class UserResponse(UserBase):
    id: int
    is_active: bool
    is_admin: bool
    is_subscribed: bool
    subscription_end_date: Optional[datetime]
    avatar: Optional[str]
    bio: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

# ========== CÜZDAN ==========
class WalletResponse(BaseModel):
    id: int
    balance: float
    user_id: int
    
    class Config:
        from_attributes = True

class DepositRequest(BaseModel):
    amount: float
    description: Optional[str] = None

class SubscriptionRequest(BaseModel):
    plan_name: str
    amount: float

class TransactionResponse(BaseModel):
    id: int
    amount: float
    transaction_type: str
    description: Optional[str]
    status: str
    created_at: datetime
    
    class Config:
        from_attributes = True

# ========== HABER ==========
class NewsCategoryBase(BaseModel):
    name: str
    description: Optional[str] = None
    icon: Optional[str] = None

class NewsCategoryCreate(NewsCategoryBase):
    pass

class NewsCategoryResponse(NewsCategoryBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class NewsBase(BaseModel):
    title: str
    content: str
    summary: Optional[str] = None
    image_url: Optional[str] = None
    is_premium: bool = False
    category_id: int

class NewsCreate(NewsBase):
    pass

class NewsUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    summary: Optional[str] = None
    image_url: Optional[str] = None
    is_premium: Optional[bool] = None
    is_published: Optional[bool] = None
    category_id: Optional[int] = None

class NewsResponse(NewsBase):
    id: int
    is_published: bool
    view_count: int
    like_count: int
    created_at: datetime
    updated_at: Optional[datetime]
    author: UserResponse
    
    class Config:
        from_attributes = True

class CommentBase(BaseModel):
    content: str

class CommentCreate(CommentBase):
    parent_id: Optional[int] = None

class CommentResponse(CommentBase):
    id: int
    like_count: int
    created_at: datetime
    updated_at: Optional[datetime]
    user: UserResponse
    replies: Optional[List['CommentResponse']] = None
    
    class Config:
        from_attributes = True

# ========== FORUM ==========
class ForumCategoryBase(BaseModel):
    name: str
    description: Optional[str] = None
    order: int = 0

class ForumCategoryCreate(ForumCategoryBase):
    pass

class ForumCategoryResponse(ForumCategoryBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class ForumPostBase(BaseModel):
    title: str
    content: str
    category_id: int

class ForumPostCreate(ForumPostBase):
    pass

class ForumPostResponse(ForumPostBase):
    id: int
    view_count: int
    like_count: int
    is_pinned: bool
    is_locked: bool
    created_at: datetime
    updated_at: Optional[datetime]
    author: UserResponse
    category: ForumCategoryResponse
    reply_count: int = 0
    
    class Config:
        from_attributes = True

class ForumReplyBase(BaseModel):
    content: str

class ForumReplyCreate(ForumReplyBase):
    pass

class ForumReplyResponse(ForumReplyBase):
    id: int
    like_count: int
    created_at: datetime
    updated_at: Optional[datetime]
    author: UserResponse
    
    class Config:
        from_attributes = True

# ========== MESAJLAŞMA ==========
class MessageBase(BaseModel):
    content: str
    receiver_id: int

class MessageCreate(MessageBase):
    pass

class MessageResponse(MessageBase):
    id: int
    is_read: bool
    read_at: Optional[datetime]
    created_at: datetime
    sender: UserResponse
    
    class Config:
        from_attributes = True

class ConversationResponse(BaseModel):
    user: UserResponse
    last_message: Optional[MessageResponse]
    unread_count: int = 0

# Pydantic model referansını güncelle
CommentResponse.model_rebuild()
