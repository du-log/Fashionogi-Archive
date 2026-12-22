from typing import Optional, List
from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, Table, DateTime, UniqueConstraint, Date, Text
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import UUID, TEXT, JSON
from sqlalchemy.orm import relationship, mapped_column, Mapped
from database import Base

import uuid

# Tags Junction Table
submission_tags = Table(
    "submission_tags",
    Base.metadata,
    Column("submission_id", Integer, ForeignKey("submissions.id", ondelete = "CASCADE"), primary_key = True),
    Column("tag_id", Integer, ForeignKey("tags.id", ondelete = "CASCADE"), primary_key = True)
)

# Favorites Join Table
user_favorites = Table(
    "user_favorites",
    Base.metadata,
    Column("user_id", Integer, ForeignKey("users.id", ondelete = "CASCADE"), primary_key = True),
    Column("submission_id", Integer, ForeignKey("submissions.id", ondelete = "CASCADE"), primary_key = True),
    Column("created_at", DateTime(timezone = True), server_default = func.now())
)

# Followers Join Table
user_followers = Table(
    "user_followers",
    Base.metadata,
    Column("follower_id", Integer, ForeignKey("users.id", ondelete = "CASCADE"), primary_key = True),
    Column("followed_id", Integer, ForeignKey("users.id", ondelete = "CASCADE"), primary_key = True),
    Column("created_at", DateTime(timezone = True), server_default = func.now())
)

# Collections Join Table
collection_items = Table(
    "collection_items",
    Base.metadata,
    Column("collection_id", Integer, ForeignKey("collections.id", ondelete = "CASCADE"), primary_key = True),
    Column("submission_id", Integer, ForeignKey("submissions.id", ondelete = "CASCADE"), primary_key = True),
    Column("added_at", DateTime(timezone = True), server_default = func.now())
)

user_collections_favorites = Table(
    "user_collections_favorites",
    Base.metadata,
    Column("user_id", Integer, ForeignKey("users.id", ondelete = "CASCADE"), primary_key = True),
    Column("collection_id", Integer, ForeignKey("collections.id", ondelete = "CASCADE"), primary_key = True),
    Column("favorited_at", DateTime(timezone = True), server_default = func.now())
)

# User Model
class User(Base):
    __tablename__ = "users"
    #ID PK
    id: Mapped[int] = mapped_column(Integer, primary_key = True, index = True)
    #Base Fields
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid = True), default = uuid.uuid4, unique = True, nullable = False)
    username: Mapped[str] = mapped_column(String(50), unique = True, index = True, nullable = False)
    email: Mapped[str] = mapped_column(String(255), unique = True, index = True, nullable = False)
    hashed_password: Mapped[Optional[str]] = mapped_column(String(255), nullable = True)
    avatar_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid = True), unique = True, nullable = True)
    #Boolean Fields
    is_admin: Mapped[bool] = mapped_column(Boolean, default = False, nullable = False)
    is_active: Mapped[bool] = mapped_column(Boolean, default = True, nullable = False)
    is_verified: Mapped[bool] = mapped_column(Boolean, default = False, server_default = 'false', nullable = False)
    #Recovery Code and OAuth
    hashed_recovery_code: Mapped[Optional[str]] = mapped_column(String, nullable = True)
    discord_id: Mapped[Optional[str]] = mapped_column(String(64), unique = True, index = True, nullable = True)
    google_id: Mapped[Optional[str]] = mapped_column(String(64), unique = True, index = True, nullable = True)
    #Discord OAuth additional fields
    discord_username: Mapped[Optional[str]] = mapped_column(String(64), nullable = True)
    discord_avatar: Mapped[Optional[str]] = mapped_column(String(256), nullable = True)
    #Google OAuth additional fields
    google_name: Mapped[Optional[str]] = mapped_column(String(128), nullable = True)
    google_email: Mapped[Optional[str]] = mapped_column(String(128), nullable = True)
    google_avatar: Mapped[Optional[str]] = mapped_column(String(256), nullable = True)

    @property
    def auth_status(self) -> dict:
        return {
            "is_verified": self.is_verified,
            "has_password": self.hashed_password is not None,
            "has_recovery_code": self.hashed_recovery_code is not None,
            "discord_linked": self.discord_id is not None,
            "discord_username": self.discord_username,
            "discord_avatar": self.discord_avatar,
            "google_linked": self.google_id is not None,
            "google_name": self.google_name,
            "google_email": self.google_email,
            "google_avatar": self.google_avatar,
        }
    #Possible unused string, not sure where to implement yet, maybe will remove
    verification_token: Mapped[str] = mapped_column(String, nullable = True)
    #General date tracking for the user i.e. joined date, activity
    created_at = mapped_column(DateTime(timezone = True), server_default = func.now(), nullable = False)
    last_login = mapped_column(DateTime(timezone = True), nullable = True)
    last_active = mapped_column(DateTime(timezone = True), nullable = True)
    #Submissions-related fields (See related models for structure)
    submissions: Mapped[List["Submission"]] = relationship("Submission", back_populates = "author", cascade = "all, delete-orphan")
    collections = relationship("Collection", back_populates = "owner", cascade = "all, delete-orphan")
    favorite_submissions = relationship("Submission", secondary = user_favorites, back_populates = "favorited_by")
    #User's profile (See UserProfile model below for structure)
    profile: Mapped[Optional["UserProfile"]] = relationship("UserProfile", back_populates = "user", uselist = False, cascade = "all, delete-orphan")
    #Followers/Following relationships
    following = relationship("User", secondary = user_followers, primaryjoin = id == user_followers.c.follower_id, secondaryjoin = id == user_followers.c.followed_id, back_populates = "followers")
    followers = relationship("User", secondary = user_followers, primaryjoin = id == user_followers.c.followed_id, secondaryjoin = id == user_followers.c.follower_id, back_populates = "following")

    equipped_title_id: Mapped[Optional[int]] = mapped_column(ForeignKey("titles.id", ondelete = "SET NULL"), nullable = True)
    equipped_title: Mapped[Optional["Title"]] = relationship("Title", lazy = "joined")

    bookmarked_collections = relationship("Collection", secondary = user_collections_favorites, back_populates = "bookmarked_by")

# User Profile Model
class UserProfile(Base):
    __tablename__ = "user_profiles"
    #ID PK
    id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete = "CASCADE"), primary_key = True, index = True)
    #Base Fields
    bio: Mapped[Optional[str]] = mapped_column(Text, index = True, nullable = True)
    server: Mapped[Optional[str]] = mapped_column(String(20), index = True, nullable = True)
    guild: Mapped[Optional[str]] = mapped_column(String(20), index = True, nullable = True)
    in_game_name: Mapped[Optional[str]] = mapped_column(String(30), index = True, nullable = True)
    main_race: Mapped[Optional[str]] = mapped_column(String(10), index = True, nullable = True)
    main_gender: Mapped[Optional[str]] = mapped_column(String(10), index = True, nullable = True)
    #Social fields, though I might remove these
    discord_username: Mapped[Optional[str]] = mapped_column(String(50), index = True, nullable = True)
    twitter_link: Mapped[Optional[str]] = mapped_column(String(100), index = True, nullable = True)
    twitch_link: Mapped[Optional[str]] = mapped_column(String(100), index = True, nullable = True)
    youtube_link: Mapped[Optional[str]] = mapped_column(String(100), index = True, nullable = True)
    #Mapping the profile back to the respective user to get other related fields like avatar and join date
    user: Mapped["User"] = relationship("User", back_populates = "profile")

    @property
    def joined(self):
        return self.user.created_at

    @property
    def avatar_id(self):
        return self.user.avatar_id.hex if self.user.avatar_id else None

    @property
    def active_title(self) -> dict:
        if self.user and self.user.equipped_title:
            return {"name": self.user.equipped_title.name, "stat_type": self.user.equipped_title.stat_type}
        return {"name": "Member", "stat_type": "default"}

# Global Equipment Dict Model
class BaseEquipment(Base):
    __tablename__ = "base_equipment"

    id: Mapped[int] = mapped_column(Integer, primary_key = True, index = True)

    name: Mapped[str] = mapped_column(String(200), unique = True, index = True, nullable = False)
    slot: Mapped[str] = mapped_column(String(20), index = True, nullable = False)

    submission_instances: Mapped[List["SubmissionEquipment"]] = relationship(
        "SubmissionEquipment",
        back_populates = "base_item"
    )

# Preset Tags Model
class BaseTags(Base):
    __tablename__ = "base_tags"

    id: Mapped[int] = mapped_column(Integer, primary_key = True, index = True)

    name: Mapped[str] = mapped_column(String(50), unique = True, index = True, nullable = False)
    is_active: Mapped[bool] = mapped_column(Boolean, default = True, nullable = False)

# Tag Model
class Tag(Base):
    __tablename__ = "tags"

    id: Mapped[int] = mapped_column(Integer, primary_key = True, index = True)

    name: Mapped[str] = mapped_column(String(50), unique = True, nullable = False)

    submissions: Mapped[List["Submission"]] = relationship(
        "Submission",
        secondary = submission_tags,
        back_populates = "tags"
    )

# Collections Model
class Collection(Base):
    __tablename__ = "collections"

    id: Mapped[int] = mapped_column(Integer, primary_key = True, index = True)

    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete = "CASCADE"), nullable = False)
    title: Mapped[str] = mapped_column(String(100), nullable = False)
    description: Mapped[str] = mapped_column(TEXT, nullable = False)
    created_at = mapped_column(DateTime(timezone = True), server_default = func.now(), nullable = False)
    views: Mapped[int] = mapped_column(Integer, default = 0, nullable = False)
    likes: Mapped[int] = mapped_column(Integer, default = 0, nullable = False)
    is_visible: Mapped[bool] = mapped_column(Boolean, default = False, server_default = "false", nullable = False)

    owner = relationship("User", back_populates = "collections")
    items = relationship("Submission", secondary = collection_items, back_populates = "in_collections")
    bookmarked_by = relationship("User", secondary = user_collections_favorites, back_populates = "bookmarked_collections")

# Submission Image Model
class SubmissionImage(Base):
    __tablename__ = "submission_images"

    id: Mapped[int] = mapped_column(Integer, primary_key = True, index = True)

    image_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid = True), default = uuid.uuid4, unique = True, nullable = False)
    submission_id: Mapped[int] = mapped_column(Integer, ForeignKey("submissions.id", ondelete = "CASCADE"), nullable = False)
    display_order: Mapped[int] = mapped_column(Integer, default = 0, nullable = False)

    submission: Mapped["Submission"] = relationship("Submission", back_populates = "images")

# Submission Equipment Model
class SubmissionEquipment(Base):
    __tablename__ = "submission_equipment"

    id: Mapped[int] = mapped_column(Integer, primary_key = True, index = True)

    submission_id: Mapped[int] = mapped_column(Integer, ForeignKey("submissions.id", ondelete = "CASCADE"), nullable = False)
    base_equipment_id: Mapped[int] = mapped_column(Integer, ForeignKey("base_equipment.id", ondelete = "RESTRICT"), nullable = False)

    dyeable: Mapped[bool] = mapped_column(Boolean, default = True, nullable = False)
    part_a: Mapped[Optional[str]] = mapped_column(String(7), nullable = True)
    part_a_rgb: Mapped[Optional[str]] = mapped_column(String(13), nullable = True)
    part_b: Mapped[Optional[str]] = mapped_column(String(7), nullable = True)
    part_b_rgb: Mapped[Optional[str]] = mapped_column(String(13), nullable = True)
    part_c: Mapped[Optional[str]] = mapped_column(String(7), nullable = True)
    part_c_rgb: Mapped[Optional[str]] = mapped_column(String(13), nullable = True)
    part_d: Mapped[Optional[str]] = mapped_column(String(7), nullable = True)
    part_d_rgb: Mapped[Optional[str]] = mapped_column(String(13), nullable = True)
    part_e: Mapped[Optional[str]] = mapped_column(String(7), nullable = True)
    part_e_rgb: Mapped[Optional[str]] = mapped_column(String(13), nullable = True)
    part_f: Mapped[Optional[str]] = mapped_column(String(7), nullable = True)
    part_f_rgb: Mapped[Optional[str]] = mapped_column(String(13), nullable = True)

    submission: Mapped["Submission"] = relationship("Submission", back_populates = "equipment")
    base_item: Mapped["BaseEquipment"] = relationship("BaseEquipment", back_populates = "submission_instances")

# Submission Model
class Submission(Base):
    __tablename__ = "submissions"

    id: Mapped[int] = mapped_column(Integer, primary_key = True, index = True)

    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete = "CASCADE"), nullable = False)
    title: Mapped[str] = mapped_column(String(100), index = True, nullable = False)
    description: Mapped[Optional[str]] = mapped_column(TEXT, nullable = True)
    gender: Mapped[str] = mapped_column(String(6), index = True, nullable = False)
    race: Mapped[str] = mapped_column(String(5), index = True, nullable = False)
    status: Mapped[str] = mapped_column(String(20), default = "pending", index = True, nullable = False)
    # "pending", "approved", "flagged", "rejected", "unlisted", "deleted"
    views: Mapped[int] = mapped_column(Integer, default = 0, server_default = '0', index = True, nullable = False)
    is_active: Mapped[bool] = mapped_column(Boolean, default = True, server_default = 'true', nullable = False)
    delete_flag: Mapped[bool] = mapped_column(Boolean, default = False, server_default = 'false', nullable = False)
    was_approved: Mapped[bool] = mapped_column(Boolean, default = False, server_default = 'false', nullable = False)
    rejected_msg: Mapped[Optional[str]] = mapped_column(TEXT, nullable = True)

    created_at = mapped_column(DateTime(timezone = True), server_default = func.now(), nullable = False)
    updated_at = mapped_column(DateTime(timezone = True), nullable = True)

    favorited_by = relationship(
        "User",
        secondary = user_favorites,
        back_populates = "favorite_submissions"
    )

    in_collections = relationship(
        "Collection",
        secondary = collection_items,
        back_populates = "items"
    )

    author: Mapped["User"] = relationship(
        "User",
        back_populates = "submissions"
    )

    images: Mapped[List["SubmissionImage"]] = relationship(
        "SubmissionImage",
        back_populates = "submission",
        cascade = "all, delete-orphan",
        order_by = "SubmissionImage.display_order"
    )

    tags = relationship(
        "Tag",
        secondary = submission_tags,
        back_populates = "submissions"
    )

    equipment: Mapped[List["SubmissionEquipment"]] = relationship(
        "SubmissionEquipment",
        back_populates = "submission",
        cascade = "all, delete-orphan"
    )

# News Model
class News(Base):
    __tablename__ = "news_announcements"

    id: Mapped[int] = mapped_column(Integer, primary_key = True, index = True)
    title: Mapped[str] = mapped_column(String(255), index = True, nullable = False)
    description: Mapped[str] = mapped_column(String(255), index = True, nullable = False)
    type: Mapped[str] = mapped_column(String(50), index = True, nullable = False)
    context = mapped_column(Text, nullable = False)
    created_at = mapped_column(DateTime(timezone = True), server_default = func.now(), nullable = False)
    author_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable = False)
    total_views: Mapped[int] = mapped_column(Integer, default = 0, server_default = "0", index = True, nullable = False)

# Daily Visitor Tracking Model (Not utilized yet)
class DailyVisitor(Base):
    __tablename__ = "daily_visitors"

    id: Mapped[int] = mapped_column(Integer, primary_key = True, index = True)

    visit_date = mapped_column(Date, server_default = func.current_date(), index = True)
    session_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid = True), nullable = False, index = True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable = True, index = True)

    __table_args__ = (
        UniqueConstraint("visit_date", "session_id", name = "uix_daily_session"),
    )

# User Titles Model (Titles actually unlocked by a user)
class UserTitle(Base):
    __tablename__ = "user_titles"

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete = "CASCADE"), primary_key = True)
    title_id: Mapped[int] = mapped_column(ForeignKey("titles.id", ondelete = "CASCADE"), primary_key = True)
    unlocked_at = mapped_column(DateTime(timezone = True), server_default = func.now(), nullable = False)

# All Titles Model (Just entire list of unlockable titles)
class Title(Base):
    __tablename__ = "titles"

    id: Mapped[int] = mapped_column(Integer, primary_key = True, index = True)
    name: Mapped[str] = mapped_column(String(50), unique = True, nullable = False)
    description: Mapped[str] = mapped_column(String(200), nullable = False)
    stat_type: Mapped[str] = mapped_column(String(30), nullable = False)
    # styles, favorites views, followers, following, hybrid, special
    requirements: Mapped[dict] = mapped_column(JSON, default = dict, server_default = "{}", nullable = False)

# Notifications Model
class Notification(Base):
    __tablename__ = "notifications"

    id: Mapped[int] = mapped_column(Integer, primary_key = True, index = True)
    created_at = mapped_column(DateTime(timezone = True), server_default = func.now(), index = True, nullable = False)

    recipient_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete = "CASCADE"), index = True, nullable = False)
    actor_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete = "CASCADE"), nullable = True)

    type: Mapped[str] = mapped_column(String(32), nullable = False)
    # Types can be: follow, favorite, submission_approved, submission_rejected, title_unlock

    submission_id: Mapped[int] = mapped_column(ForeignKey("submissions.id", ondelete = "CASCADE"), nullable = True)
    submission_title: Mapped[str] = mapped_column(String(100), index = True, nullable = True)
    message: Mapped[str] = mapped_column(String(255), nullable = True)
    # Only used if a submission was rejected

    is_read: Mapped[bool] = mapped_column(Boolean, default = False, server_default = "false", index = True, nullable = False)