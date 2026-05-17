from pydantic import BaseModel, EmailStr
from datetime import datetime


class RegisterSchema(BaseModel):
    email: EmailStr
    password: str


class LoginSchema(BaseModel):
    email: EmailStr
    password: str


class NoteSchema(BaseModel):
    title: str
    content: str


class ShareSchema(BaseModel):
    share_with_email: EmailStr


class NoteResponse(BaseModel):
    id: int
    title: str
    content: str
    is_pinned: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True