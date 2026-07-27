from sqlalchemy import Column, Integer, String, Boolean, DateTime, Float, Text, ForeignKey, Index, Enum, JSON, Table
from sqlalchemy.orm import relationship, backref
from sqlalchemy.sql import func
from app.database import Base
import enum

# ========== ENUMLAR ==========
class PrivacyLevel(str, enum.Enum):
    PUBLIC = "public"
    FOLLOWERS = "followers"
    PRIVATE = "private"

class FriendshipStatus(str, enum.Enum):
    PENDING = "pending"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    BLOCKED = "blocked"

class NotificationType(str, enum.Enum):
    FRIEND_REQUEST = "friend_request"
    FRIEND_ACCEPTED = "friend_accepted"
    NEW_MESSAGE = "new_message"
    NEW_POST = "new_post"
    NEW_COMMENT = "new_comment"
    LIKE = "like"
    FOLLOW = "follow"
    REPLY = "reply"
    MENTION = "mention"
    AWARD = "award"

class VoteType(str, enum.Enum):
    UPVOTE = "upvote"
    DOWNVOTE = "downvote"

class PostType(str, enum.Enum):
    DISCUSSION = "discussion"
    QUESTION = "question"
    POLL = "poll"
    ARTICLE = "article"

class PostStatus(str, enum.Enum):
    PUBLISHED = "published"
    DRAFT = "draft"
    ARCHIVED = "archived"
    REMOVED = "removed"

class AwardType(str, enum.Enum):
    GOLD = "gold"
    SILVER = "silver"
    BRONZE = "bronze"
    PLATINUM = "platinum"

# ========== KULLANICI ==========
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    full_name = Column(String(100), nullable=False)
    hashed_password = Column(String(200), nullable=False)
    avatar = Column(String(500), nullable=True)
    bio = Column(Text, nullable=True)
    location = Column(String(100), nullable=True)
    website = Column(String(200), nullable=True)
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    is_verified = Column(Boolean, default=False)
    is_subscribed = Column(Boolean, default=False)
    subscription_end_date = Column(DateTime, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    profile_privacy = Column(Enum(PrivacyLevel), default=PrivacyLevel.PUBLIC)
    email_privacy = Column(Enum(PrivacyLevel), default=PrivacyLevel.PRIVATE)
    last_seen = Column(DateTime(timezone=True), nullable=True)
    is_online = Column(Boolean, default=False)
    
    karma_points = Column(Integer, default=0)
    post_count = Column(Integer, default=0)
    comment_count = Column(Integer, default=0)
    award_count = Column(Integer, default=0)
    
    # İlişkiler
    news = relationship("News", back_populates="author")
    news_likes = relationship("NewsLike", back_populates="user")
    saved_news = relationship("SavedNews", back_populates="user")
    
    forum_posts = relationship("ForumPost", back_populates="author")
    forum_comments = relationship("ForumComment", back_populates="author")
    forum_votes = relationship("ForumVote", back_populates="user")
    forum_awards = relationship("ForumAward", back_populates="user")
    saved_posts = relationship("SavedPost", back_populates="user")
    
    comments = relationship("Comment", back_populates="user")
    wallet = relationship("Wallet", back_populates="user", uselist=False)
    sent_messages = relationship("Message", foreign_keys="Message.sender_id", back_populates="sender")
    received_messages = relationship("Message", foreign_keys="Message.receiver_id", back_populates="receiver")
    
    following = relationship("Follow", foreign_keys="Follow.follower_id", back_populates="follower")
    followers = relationship("Follow", foreign_keys="Follow.followed_id", back_populates="followed")
    
    friendships = relationship("Friendship", foreign_keys="Friendship.user_id", back_populates="user")
    friend_requests = relationship("Friendship", foreign_keys="Friendship.friend_id", back_populates="friend")
    
    notifications = relationship("Notification", foreign_keys="Notification.user_id", back_populates="user")

# ========== TAKİP SİSTEMİ ==========
class Follow(Base):
    __tablename__ = "follows"
    
    id = Column(Integer, primary_key=True)
    follower_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    followed_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    follower = relationship("User", foreign_keys=[follower_id], back_populates="following")
    followed = relationship("User", foreign_keys=[followed_id], back_populates="followers")

# ========== ARKADAŞLIK ==========
class Friendship(Base):
    __tablename__ = "friendships"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    friend_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    status = Column(Enum(FriendshipStatus), default=FriendshipStatus.PENDING)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    user = relationship("User", foreign_keys=[user_id], back_populates="friendships")
    friend = relationship("User", foreign_keys=[friend_id], back_populates="friend_requests")

# ========== BİLDİRİM ==========
class Notification(Base):
    __tablename__ = "notifications"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    type = Column(Enum(NotificationType), nullable=False)
    title = Column(String(200), nullable=False)
    message = Column(Text, nullable=False)
    data = Column(Text, nullable=True)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    user = relationship("User", foreign_keys=[user_id], back_populates="notifications")

# ========== CÜZDAN ==========
class Wallet(Base):
    __tablename__ = "wallets"
    
    id = Column(Integer, primary_key=True)
    balance = Column(Float, default=0.0)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    
    user = relationship("User", back_populates="wallet")
    transactions = relationship("Transaction", back_populates="wallet")

class Transaction(Base):
    __tablename__ = "transactions"
    
    id = Column(Integer, primary_key=True)
    amount = Column(Float, nullable=False)
    transaction_type = Column(String(20), nullable=False)
    description = Column(String(200))
    status = Column(String(20), default="pending")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    wallet_id = Column(Integer, ForeignKey("wallets.id"))
    
    wallet = relationship("Wallet", back_populates="transactions")

# ========== KATEGORİLER ==========
class Category(Base):
    __tablename__ = "categories"
    
    id = Column(Integer, primary_key=True)
    name = Column(String(50), unique=True, nullable=False)
    slug = Column(String(50), unique=True, nullable=False)
    description = Column(String(200))
    icon = Column(String(50), default="📰")
    color = Column(String(7), default="#3b82f6")
    parent_id = Column(Integer, ForeignKey("categories.id"), nullable=True)
    order = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    children = relationship("Category", backref=backref("parent", remote_side=[id]))
    news = relationship("News", back_populates="category")

# ========== HABER ETİKETLERİ ==========
class Tag(Base):
    __tablename__ = "tags"
    
    id = Column(Integer, primary_key=True)
    name = Column(String(50), unique=True, nullable=False)
    slug = Column(String(50), unique=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    news = relationship("NewsTag", back_populates="tag")

class NewsTag(Base):
    __tablename__ = "news_tags"
    
    id = Column(Integer, primary_key=True)
    news_id = Column(Integer, ForeignKey("news.id"), nullable=False)
    tag_id = Column(Integer, ForeignKey("tags.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    news = relationship("News", back_populates="tags")
    tag = relationship("Tag", back_populates="news")

# ========== HABERLER ==========
class News(Base):
    __tablename__ = "news"
    
    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    slug = Column(String(200), unique=True, nullable=False)
    content = Column(Text, nullable=False)
    excerpt = Column(String(500))
    cover_image = Column(Text)
    images = Column(JSON, default=[])
    video_url = Column(String(500), nullable=True)
    is_premium = Column(Boolean, default=False)
    is_published = Column(Boolean, default=False)
    is_featured = Column(Boolean, default=False)
    is_breaking = Column(Boolean, default=False)
    is_trending = Column(Boolean, default=False)
    is_editor_pick = Column(Boolean, default=False)
    is_sponsored = Column(Boolean, default=False)
    view_count = Column(Integer, default=0)
    like_count = Column(Integer, default=0)
    share_count = Column(Integer, default=0)
    read_time = Column(Integer, default=1)
    published_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    author_id = Column(Integer, ForeignKey("users.id"))
    category_id = Column(Integer, ForeignKey("categories.id"))
    
    author = relationship("User", back_populates="news")
    category = relationship("Category", back_populates="news")
    tags = relationship("NewsTag", back_populates="news")
    comments = relationship("Comment", back_populates="news")
    likes = relationship("NewsLike", back_populates="news")
    saved_by = relationship("SavedNews", back_populates="news")

# ========== HABER BEĞENİ ==========
class NewsLike(Base):
    __tablename__ = "news_likes"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    news_id = Column(Integer, ForeignKey("news.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    user = relationship("User", back_populates="news_likes")
    news = relationship("News", back_populates="likes")

# ========== KAYDEDİLEN HABER ==========
class SavedNews(Base):
    __tablename__ = "saved_news"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    news_id = Column(Integer, ForeignKey("news.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    user = relationship("User", back_populates="saved_news")
    news = relationship("News", back_populates="saved_by")

# ========== HABER YORUMLARI ==========
class Comment(Base):
    __tablename__ = "comments"
    
    id = Column(Integer, primary_key=True)
    content = Column(Text, nullable=False)
    like_count = Column(Integer, default=0)
    is_approved = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    user_id = Column(Integer, ForeignKey("users.id"))
    news_id = Column(Integer, ForeignKey("news.id"))
    parent_id = Column(Integer, ForeignKey("comments.id"), nullable=True)
    
    user = relationship("User", back_populates="comments")
    news = relationship("News", back_populates="comments")
    replies = relationship("Comment", backref=backref("parent", remote_side=[id]))

# ========== FORUM ==========
class ForumCategory(Base):
    __tablename__ = "forum_categories"
    
    id = Column(Integer, primary_key=True)
    name = Column(String(50), unique=True, nullable=False)
    slug = Column(String(50), unique=True, nullable=False)
    description = Column(String(200))
    icon = Column(String(50), default="📁")
    color = Column(String(7), default="#3b82f6")
    order = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    posts = relationship("ForumPost", back_populates="category")

class ForumPost(Base):
    __tablename__ = "forum_posts"
    
    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    slug = Column(String(200), unique=True, nullable=False)
    content = Column(Text, nullable=False)
    content_html = Column(Text, nullable=True)
    post_type = Column(Enum(PostType), default=PostType.DISCUSSION)
    status = Column(Enum(PostStatus), default=PostStatus.PUBLISHED)
    
    image_url = Column(Text, nullable=True)
    images = Column(JSON, default=[])
    video_url = Column(String(500), nullable=True)
    
    view_count = Column(Integer, default=0)
    upvote_count = Column(Integer, default=0)
    downvote_count = Column(Integer, default=0)
    comment_count = Column(Integer, default=0)
    share_count = Column(Integer, default=0)
    save_count = Column(Integer, default=0)
    
    is_pinned = Column(Boolean, default=False)
    is_locked = Column(Boolean, default=False)
    is_nsfw = Column(Boolean, default=False)
    is_spoiler = Column(Boolean, default=False)
    is_archived = Column(Boolean, default=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    pinned_at = Column(DateTime(timezone=True), nullable=True)
    archived_at = Column(DateTime(timezone=True), nullable=True)
    
    author_id = Column(Integer, ForeignKey("users.id"))
    category_id = Column(Integer, ForeignKey("forum_categories.id"))
    
    author = relationship("User", back_populates="forum_posts")
    category = relationship("ForumCategory", back_populates="posts")
    comments = relationship("ForumComment", back_populates="post")
    votes = relationship("ForumVote", back_populates="post")
    awards = relationship("ForumAward", back_populates="post")
    saved_by = relationship("SavedPost", back_populates="post")

class ForumComment(Base):
    __tablename__ = "forum_comments"
    
    id = Column(Integer, primary_key=True)
    content = Column(Text, nullable=False)
    content_html = Column(Text, nullable=True)
    upvote_count = Column(Integer, default=0)
    downvote_count = Column(Integer, default=0)
    reply_count = Column(Integer, default=0)
    
    is_removed = Column(Boolean, default=False)
    is_spoiler = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    author_id = Column(Integer, ForeignKey("users.id"))
    post_id = Column(Integer, ForeignKey("forum_posts.id"))
    parent_id = Column(Integer, ForeignKey("forum_comments.id"), nullable=True)
    
    author = relationship("User", back_populates="forum_comments")
    post = relationship("ForumPost", back_populates="comments")
    parent = relationship("ForumComment", backref=backref("replies", remote_side=[id]))
    votes = relationship("CommentVote", back_populates="comment")

class ForumVote(Base):
    __tablename__ = "forum_votes"
    
    id = Column(Integer, primary_key=True)
    vote_type = Column(Enum(VoteType), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    post_id = Column(Integer, ForeignKey("forum_posts.id"), nullable=False)
    
    user = relationship("User", back_populates="forum_votes")
    post = relationship("ForumPost", back_populates="votes")

class CommentVote(Base):
    __tablename__ = "comment_votes"
    
    id = Column(Integer, primary_key=True)
    vote_type = Column(Enum(VoteType), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    comment_id = Column(Integer, ForeignKey("forum_comments.id"), nullable=False)
    
    user = relationship("User")
    comment = relationship("ForumComment", back_populates="votes")

class SavedPost(Base):
    __tablename__ = "saved_posts"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    post_id = Column(Integer, ForeignKey("forum_posts.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    user = relationship("User", back_populates="saved_posts")
    post = relationship("ForumPost", back_populates="saved_by")

class Award(Base):
    __tablename__ = "awards"
    
    id = Column(Integer, primary_key=True)
    name = Column(String(50), nullable=False)
    type = Column(Enum(AwardType), nullable=False)
    description = Column(Text)
    icon = Column(String(50))
    price = Column(Float, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class ForumAward(Base):
    __tablename__ = "forum_awards"
    
    id = Column(Integer, primary_key=True)
    post_id = Column(Integer, ForeignKey("forum_posts.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    award_id = Column(Integer, ForeignKey("awards.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    post = relationship("ForumPost", back_populates="awards")
    user = relationship("User", back_populates="forum_awards")
    award = relationship("Award")

# ========== MESAJLAŞMA ==========
class Message(Base):
    __tablename__ = "messages"
    
    id = Column(Integer, primary_key=True)
    content = Column(Text, nullable=False)
    is_read = Column(Boolean, default=False)
    read_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    sender_id = Column(Integer, ForeignKey("users.id"))
    receiver_id = Column(Integer, ForeignKey("users.id"))
    
    sender = relationship("User", foreign_keys=[sender_id], back_populates="sent_messages")
    receiver = relationship("User", foreign_keys=[receiver_id], back_populates="received_messages")
