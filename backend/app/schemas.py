from pydantic import BaseModel, EmailStr, Field, validator
from datetime import datetime
from typing import Optional, List

# ========== KULLANICI ==========
class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    full_name: str = Field(..., min_length=2, max_length=100)

class UserCreate(UserBase):
    password: str = Field(..., min_length=6, max_length=72)

class UserLogin(BaseModel):
    username: str
    password: str

class UserResponse(UserBase):
    id: int
    is_active: bool
    is_admin: bool
    is_subscribed: bool
    is_verified: bool = False
    subscription_end_date: Optional[datetime] = None
    avatar: Optional[str] = None
    bio: Optional[str] = None
    karma_points: int = 0
    post_count: int = 0
    comment_count: int = 0
    created_at: datetime
    
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

# ========== KATEGORİ ==========
class CategoryBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=50)
    description: Optional[str] = None
    icon: Optional[str] = None
    color: str = "#3b82f6"
    parent_id: Optional[int] = None
    order: int = 0
    is_active: bool = True

class CategoryCreate(CategoryBase):
    pass

class CategoryResponse(CategoryBase):
    id: int
    slug: str
    created_at: datetime
    
    class Config:
        from_attributes = True

# ========== ETİKET ==========
class TagBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=50)

class TagCreate(TagBase):
    pass

class TagResponse(TagBase):
    id: int
    slug: str
    created_at: datetime
    
    class Config:
        from_attributes = True

# ========== HABER ==========
class NewsBase(BaseModel):
    title: str = Field(..., min_length=3, max_length=200)
    content: str = Field(..., min_length=10)
    excerpt: Optional[str] = None  # Özet (summary yerine excerpt kullanıyoruz)
    cover_image: Optional[str] = None
    images: Optional[List[str]] = []
    video_url: Optional[str] = None
    is_premium: bool = False
    is_published: bool = False
    is_featured: bool = False
    is_breaking: bool = False
    is_trending: bool = False
    is_editor_pick: bool = False
    is_sponsored: bool = False
    category_id: int
    tags: Optional[List[str]] = []

class NewsCreate(NewsBase):
    pass

class NewsUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    excerpt: Optional[str] = None
    cover_image: Optional[str] = None
    images: Optional[List[str]] = None
    video_url: Optional[str] = None
    is_premium: Optional[bool] = None
    is_published: Optional[bool] = None
    is_featured: Optional[bool] = None
    is_breaking: Optional[bool] = None
    is_trending: Optional[bool] = None
    is_editor_pick: Optional[bool] = None
    is_sponsored: Optional[bool] = None
    category_id: Optional[int] = None
    tags: Optional[List[str]] = None

class NewsResponse(NewsBase):
    id: int
    slug: str
    view_count: int
    like_count: int
    share_count: int = 0
    read_time: int = 1
    published_at: Optional[datetime]
    created_at: datetime
    updated_at: Optional[datetime]
    author: UserResponse
    category: Optional[CategoryResponse]
    tags: Optional[List[TagResponse]]
    is_liked: bool = False
    is_saved: bool = False
    
    class Config:
        from_attributes = True

# ========== HABER BEĞENİ ==========
class NewsLikeResponse(BaseModel):
    id: int
    user_id: int
    news_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

# ========== KAYDEDİLEN HABER ==========
class SavedNewsResponse(BaseModel):
    id: int
    user_id: int
    news_id: int
    created_at: datetime
    news: Optional[NewsResponse]
    
    class Config:
        from_attributes = True

# ========== CÜZDAN ==========
class WalletResponse(BaseModel):
    id: int
    balance: float
    user_id: int
    
    class Config:
        from_attributes = True

class DepositRequest(BaseModel):
    amount: float = Field(..., gt=0)
    description: Optional[str] = None

class SubscriptionRequest(BaseModel):
    plan_name: str
    amount: float = Field(..., gt=0)

class TransactionResponse(BaseModel):
    id: int
    amount: float
    transaction_type: str
    description: Optional[str]
    status: str
    created_at: datetime
    
    class Config:
        from_attributes = True

# ========== HABER KATEGORİLERİ (Eski) ==========
class NewsCategoryBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=50)
    description: Optional[str] = None
    icon: Optional[str] = None

class NewsCategoryCreate(NewsCategoryBase):
    pass

class NewsCategoryResponse(NewsCategoryBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

# ========== HABER YORUMLARI ==========
class CommentBase(BaseModel):
    content: str = Field(..., min_length=1, max_length=1000)

class CommentCreate(CommentBase):
    parent_id: Optional[int] = None

class CommentResponse(CommentBase):
    id: int
    like_count: int
    is_approved: bool = True
    created_at: datetime
    updated_at: Optional[datetime]
    user: UserResponse
    replies: Optional[List['CommentResponse']] = None
    
    class Config:
        from_attributes = True

# ========== FORUM KATEGORİLERİ ==========
class ForumCategoryBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=50)
    description: Optional[str] = None
    icon: Optional[str] = None
    color: str = "#3b82f6"
    order: int = 0
    is_active: bool = True

class ForumCategoryCreate(ForumCategoryBase):
    pass

class ForumCategoryResponse(ForumCategoryBase):
    id: int
    slug: str
    created_at: datetime
    
    class Config:
        from_attributes = True

# ========== FORUM POSTALARI ==========
class ForumPostBase(BaseModel):
    title: str = Field(..., min_length=3, max_length=200)
    content: str = Field(..., min_length=10)
    post_type: str = "discussion"
    category_id: Optional[int] = None
    image_url: Optional[str] = None
    images: Optional[List[str]] = []
    video_url: Optional[str] = None
    is_nsfw: bool = False
    is_spoiler: bool = False

class ForumPostCreate(ForumPostBase):
    pass

class ForumPostUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=3, max_length=200)
    content: Optional[str] = Field(None, min_length=10)
    post_type: Optional[str] = None
    category_id: Optional[int] = None
    image_url: Optional[str] = None
    images: Optional[List[str]] = None
    video_url: Optional[str] = None
    is_nsfw: Optional[bool] = None
    is_spoiler: Optional[bool] = None
    is_pinned: Optional[bool] = None
    is_locked: Optional[bool] = None

class ForumPostResponse(ForumPostBase):
    id: int
    slug: str
    view_count: int
    upvote_count: int
    downvote_count: int
    comment_count: int
    share_count: int
    save_count: int
    is_pinned: bool
    is_locked: bool
    is_archived: bool
    created_at: datetime
    updated_at: Optional[datetime]
    author: UserResponse
    category: Optional[ForumCategoryResponse]
    user_vote: Optional[str] = None
    is_saved: bool = False
    
    class Config:
        from_attributes = True

# ========== FORUM YORUMLARI ==========
class ForumCommentBase(BaseModel):
    content: str = Field(..., min_length=1, max_length=10000)

class ForumCommentCreate(ForumCommentBase):
    parent_id: Optional[int] = None

class ForumCommentUpdate(BaseModel):
    content: str = Field(..., min_length=1, max_length=10000)

class ForumCommentResponse(ForumCommentBase):
    id: int
    upvote_count: int
    downvote_count: int
    reply_count: int = 0
    is_removed: bool = False
    created_at: datetime
    updated_at: Optional[datetime]
    author: UserResponse
    replies: Optional[List['ForumCommentResponse']] = None
    user_vote: Optional[str] = None
    
    class Config:
        from_attributes = True

# ========== MESAJLAŞMA ==========
class MessageBase(BaseModel):
    content: str = Field(..., min_length=1, max_length=2000)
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

# ========== PYDANTIC MODEL REFERANSI ==========
CommentResponse.model_rebuild()
ForumCommentResponse.model_rebuild()
