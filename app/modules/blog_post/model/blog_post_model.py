from dataclasses import dataclass
from datetime import datetime
from typing import Dict, Optional

from pydantic import BaseModel, Field, validator

class PostDetails(BaseModel):
    subject: str
    audience: str
    emotions: str
    goal: str

class BlogPostModel(BaseModel):
    thread_id: Optional[str] = None
    original_post: Optional[str] = None
    edited_post: Optional[str] = None
    created_at: Optional[datetime] = None
    created_by: Optional[str] = None
    last_updated_at: Optional[datetime] = None
    last_updated_by: Optional[str] = None
    keyword_id: Optional[str] = None
    excerpt: Optional[str] = None
    image_idea: Optional[str] = None
    image_text: Optional[str] = None
    alt: Optional[str] = None
    caption: Optional[str] = None
    description: Optional[str] = None
    banner_image: Optional[str] = None
    thumbnail_image: Optional[str] = None
    inline_image: Optional[str] = None
    new_image: Optional[str] = None
    post_details: Optional[PostDetails] = None
    title: Optional[str] = None
    slug: Optional[str] = None
    seo_title: Optional[str] = None
    meta_description: Optional[str] = None

    @validator('*', pre=True)
    def check_extra_attributes(cls, v, values, **kwargs):
        for field_name in values:
            if field_name not in cls.__annotations__:
                raise ValueError(f"Extra attribute '{field_name}' not allowed.")
        return v

    class Config:
        extra = 'forbid'