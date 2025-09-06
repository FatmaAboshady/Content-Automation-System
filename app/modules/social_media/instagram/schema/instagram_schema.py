from datetime import date, datetime
import re
from typing import Dict, Optional
from pydantic import BaseModel, Field, validator

from app.core.validators.string_validators import validate_alphanumeric

class BaseValidatorModel(BaseModel):
    @validator('*', pre=True)
    def check_extra_attributes(cls, v, values, **kwargs):
        for field_name in values:
            if field_name not in cls.__annotations__:
                raise ValueError(f"Extra attribute '{field_name}' not allowed.")
        return v

    class Config:
        extra = 'forbid'
class Container(BaseValidatorModel):
    image_url: str = Field(description = 'Post image url')
    caption: str = Field(description = 'Post description')
    blog_post_id: Optional[str] = Field(description = 'Blog post id')

class InstagramPost(BaseValidatorModel):
    user_name: str = Field(..., description = 'User name')
    blog_post_id: Optional[str] = Field(description = 'Blog post id')
    link: Optional[str] = Field(None, description = 'If you want to add link with the post')

    @validator('blog_post_id')
    def validate_blog_post_id(v):
        return validate_alphanumeric(v)

    @validator('link')
    def validate_link(cls, v):
        if not re.match(r'^[a-zA-Z0-9_/:.-]+$', v):
            raise ValueError("Invalid characters in link. Only alphanumeric characters, underscores, and hyphens are allowed.")
        return v

class SchedulePost(BaseValidatorModel):
    instagram_post_id: str = Field(..., description='X tweet id')
    schedule_dict: Dict[str, str]

    @validator('instagram_post_id')
    def validate_x_tweet_id(v):
        return validate_alphanumeric(v)

    @validator('schedule_dict')
    def validate_schedule_dict(cls, value):
        now = datetime.now()
        for date_str, time_str in value.items():
            try:
                scheduled_date = datetime.strptime(date_str, '%Y-%m-%d').date()
                scheduled_time = datetime.strptime(time_str, '%H:%M').time()
                
                if scheduled_date < date.today():
                    raise ValueError(f"Invalid date: {date_str}. Date must be today or later.")

                if scheduled_date == date.today() and scheduled_time <= now.time():
                    raise ValueError(f"Invalid time: {time_str}. Time must be after the current time.")
            except ValueError as e:
                raise ValueError(f"Validation error: {str(e)}")
        return value
    
class PostId(BaseValidatorModel):
    media_id: str = Field(..., description='X tweet id')

    @validator('media_id')
    def validate_x_tweet_id(v):
        return validate_alphanumeric(v)
    
class UpdateScheduledInstagramBlogPost(BaseModel):
    post_id: str = Field(..., description = 'The post id')
    content: str = Field(..., description = 'The post content')
    time: str = Field(..., description = 'The schedule time')
    date: str = Field(..., description = 'The schedule day')
    time_zone: str = Field(..., description = 'The schedule time zone')