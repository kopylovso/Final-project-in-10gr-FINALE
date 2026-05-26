from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional, List

class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    full_name: str = Field(..., min_length=2, max_length=100)
    role: str = "student"
    grade: Optional[str] = None
    subject: Optional[str] = None
    bio: Optional[str] = ""

class UserCreate(UserBase):
    password: str = Field(..., min_length=6)

class UserLogin(BaseModel):
    username: str
    password: str

class UserOut(BaseModel):
    id: int
    username: str
    email: str
    full_name: str
    role: str
    grade: Optional[str]
    subject: Optional[str]
    bio: str
    created_at: datetime

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut

class PostCreate(BaseModel):
    content: str = Field(..., min_length=1)
    type: str = "post"
    group_id: Optional[int] = None

class PostOut(BaseModel):
    id: int
    content: str
    type: str
    created_at: datetime
    author_id: int
    author_name: str
    group_id: Optional[int]
    likes_count: int = 0
    comments_count: int = 0
    liked_by_me: bool = False

    class Config:
        from_attributes = True

class CommentCreate(BaseModel):
    content: str = Field(..., min_length=1)

class CommentOut(BaseModel):
    id: int
    content: str
    created_at: datetime
    author_id: int
    author_name: str
    post_id: int

    class Config:
        from_attributes = True

class GroupCreate(BaseModel):
    name: str = Field(..., min_length=3, max_length=100)
    description: str = Field(..., min_length=1)
    icon: str = "📌"

class GroupOut(BaseModel):
    id: int
    name: str
    description: str
    icon: str
    creator_id: int
    members_count: int = 0
    created_at: datetime

    class Config:
        from_attributes = True

class EventCreate(BaseModel):
    title: str = Field(..., min_length=3)
    description: str = ""
    date: datetime

class EventOut(EventCreate):
    id: int
    author_id: int
    created_at: datetime

    class Config:
        from_attributes = True

class MessageCreate(BaseModel):
    receiver_id: int
    subject: Optional[str] = ""
    text: str = Field(..., min_length=1)

class MessageOut(BaseModel):
    id: int
    subject: Optional[str]
    text: str
    created_at: datetime
    is_read: bool
    sender_id: int
    sender_name: str
    receiver_id: int
    receiver_name: str

    class Config:
        from_attributes = True