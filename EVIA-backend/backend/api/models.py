import os
import re
from typing import Optional
from typing_extensions import Self
from datetime import datetime

from sqlmodel import SQLModel, Relationship, Field
from pydantic import EmailStr, field_validator, model_validator, validator


class Token(SQLModel, table=True):
    access_token: str | None = Field(default=None, primary_key=True)
    token_type: str


class TokenData(SQLModel):
    username: str | None = None


class UserAuthenticate(SQLModel):
    username: str
    password: str


class BaseInteractionUser(SQLModel):
    username: str
    full_name: str
    email: EmailStr
    is_admin: bool = False


class UserCreate(BaseInteractionUser):
    password: str

    @field_validator("password")
    @classmethod
    def check_password(cls, value):
        return validate_password(value)

    @field_validator("username")
    @classmethod
    def check_username(cls, value):
        return validate_username(value)



def validate_password(value: str) -> str:
    value = str(value)
    if len(value) < 8:
        raise ValueError("Password must contain at least 8 characters")
    return value

def validate_username(value: str) -> str:
    value = str(value)
    if re.findall(r"\s+", value):
        raise ValueError("Username can't contain spaces")
    return value

class User(BaseInteractionUser, table=True):
    id: int | None = Field(default=None, primary_key=True)
    disabled: bool | None = None
    username: str = Field(unique=True, index=True)
    hashed_password: str
    is_admin: bool = Field(default=False)
    data_retention_accepted: bool = Field(default=False)

    chats: list["Chat"] | None = Relationship(back_populates="user", cascade_delete=True)
    prompts: list["SystemPrompt"] | None = Relationship(back_populates="user")


class Chat(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str | None = "New Chat"
    user_id: int | None = Field(foreign_key="user.id")
    user: User | None = Relationship(back_populates="chats")
    last_used_at: datetime | None = Field(default=None)
    transcripts: list["Transcript"] | None = Relationship(back_populates="chat", cascade_delete=True)


class Transcript(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    chat_id: int | None = Field(foreign_key="chat.id")
    content: str
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    chat: Chat | None = Relationship(back_populates="transcripts")


class SystemPrompt(SQLModel, table=True):
    __tablename__ = "system_prompts"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    description: Optional[str] = None
    content: str
    language: str = Field(default="en")
    is_active: bool = Field(default=False)
    user_id: int | None = Field(foreign_key="user.id")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    user: User | None = Relationship(back_populates="prompts")

    @validator('is_active')
    def validate_active_state(cls, v, values):
        """Validate that only one prompt can be active at a time."""
        # We'll handle this validation in the service layer instead
        return v

    class Config:
        arbitrary_types_allowed = True
