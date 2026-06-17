"""Skill schemas."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class SkillResponse(BaseModel):
    id: int
    name: str
    title: str
    category: str
    description: str
    version: str
    file_size: int
    downloads: int
    created_at: datetime

    model_config = {"from_attributes": True}


class SkillSquareItem(BaseModel):
    """Lightweight skill info sent to the client marketplace."""
    id: int
    name: str
    title: str
    category: str
    description: str
    version: str
    downloads: int


class SkillCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    title: str = Field(default="", max_length=200)
    category: str = Field(default="", max_length=50)
    description: str = Field(default="")
    version: str = Field(default="1.0.0", max_length=20)
