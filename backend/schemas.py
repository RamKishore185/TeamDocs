"""Validated incoming API payloads."""
from typing import Literal
from pydantic import BaseModel, Field, field_validator
from .config import MAX_CONTENT


class Login(BaseModel):
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=1, max_length=256)


class NewDocument(BaseModel):
    title: str = Field(default='Untitled document', min_length=1, max_length=120)

    @field_validator('title')
    @classmethod
    def nonblank(cls, value):
        value = value.strip()
        if not value:
            raise ValueError('Title cannot be blank.')
        return value


class UpdateDocument(NewDocument):
    content: str = Field(max_length=MAX_CONTENT)
    revision: int = Field(ge=1)


class GrantAccess(BaseModel):
    email: str = Field(min_length=3, max_length=254)
    role: Literal['viewer', 'editor'] = 'editor'
