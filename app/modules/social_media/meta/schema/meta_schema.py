from datetime import date, datetime, timezone
import re
from typing import Dict, List, Optional
from pydantic import BaseModel, Field, HttpUrl, field_validator, validator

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

class City(BaseModel):
    key: str = Field(description = 'The city key')
    name: str = Field(description = 'The city name')

class GeoLocations(BaseModel):
    countries: List[str] = Field(description = 'The countries names')
    # cities: List[City ]= Field(description = 'the cities')

class Targeting(BaseModel):
    geo_locations: GeoLocations

class MetaBlogPost(BaseValidatorModel):
    user_name: str = Field(..., description = 'User name')
    blog_post_id: str = Field(..., description='Blog post id')
    link: Optional[str] = Field(None, description = 'If you want to add link with the post')
    published: Optional[bool] = Field(False, description = 'If client want to schedule the post or publish it now')
    scheduled_publish_time: Optional[int] = Field(None, description = 'Post publish time - unix_time_stamp_of_a_future_date')
    targeting: Optional[Targeting] = Field(None, description = 'Post targeting place')

    @validator('blog_post_id')
    def validate_blog_post_id(v):
        return validate_alphanumeric(v)

    @validator('link')
    def validate_link(cls, v):
        if not re.match(r'^[a-zA-Z0-9_/:.-]+$', v):
            raise ValueError("Invalid characters in link. Only alphanumeric characters, underscores, and hyphens are allowed.")
        return v
    
    @validator('scheduled_publish_time')
    def validate_publish_date(cls, v):
        current_utc_date = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)

        publish_datetime = datetime.fromtimestamp(v, timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)

        print(current_utc_date, '---------------')
        print(v)
        print(publish_datetime)
        if publish_datetime < current_utc_date:
            raise ValueError("Publish date must be today or later.")
        return v

class MetaPost(BaseValidatorModel):
    message: Optional[str] = Field(None, description = 'The post content')
    link: Optional[str] = Field(None, description = 'If you want to add link with the post')
    published: Optional[bool] = Field(False, description = 'If client want to schedule the post or publish it now')
    scheduled_publish_time: Optional[int] = Field(None, description = 'Post publish time - unix_time_stamp_of_a_future_date')
    targeting: Optional[Targeting] = Field(None, description = 'Post targeting place')
    created_by: str = Field(..., description = 'Created by name')

    @validator('link')
    def validate_link(cls, v):
        if not re.match(r'^[a-zA-Z0-9_/:.-]+$', v):
            raise ValueError("Invalid characters in link. Only alphanumeric characters, underscores, and hyphens are allowed.")
        return v
 
class SchedulePost(BaseValidatorModel):
    meta_post_id: str = Field(..., description='X tweet id')
    schedule_dict: Dict[str, str]

    @field_validator('meta_post_id')
    def validate_x_tweet_id(v):
        return validate_alphanumeric(v)

    @field_validator('schedule_dict')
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

class MetaPostWithPhoto(BaseModel):
    caption: Optional[str] = Field(None, description = 'The post content')
    published: Optional[bool] = Field(False, description = 'If client want to schedule the post or publish it now')
    scheduled_publish_time: Optional[int] = Field(None, description = 'Post publish time - unix_time_stamp_of_a_future_date')
    targeting: Optional[Targeting] = Field(None, description = 'Post targeting place')
    image_url: Optional[str] = Field(None, description = 'Image url')


class UpdateMetaBlogPost(BaseModel):
    post_id: str = Field(..., description = 'The post id')
    content: Optional[str] = Field(None, description = 'The post content')
    scheduled_publish_time: Optional[int] = Field(None, description = 'Post publish time - unix_time_stamp_of_a_future_date')
    targeting: Optional[Targeting] = Field(None, description = 'Post targeting place')
    image_url: Optional[str] = Field(None, description = 'Image url')

class UpdateMetaPost(BaseModel):
    post_id: str = Field(..., description = 'The post id')
    message: Optional[str] = Field(None, description = 'The post content')
    scheduled_publish_time: Optional[int] = Field(None, description = 'Post publish time - unix_time_stamp_of_a_future_date')
    targeting: Optional[Targeting] = Field(None, description = 'Post targeting place')

class publishPost(BaseValidatorModel):
    post_id: str = Field(..., description = 'The post id')
    message: Optional[str] = Field(None, description = 'The post content')
    published: Optional[bool] = Field(False, description = 'If client want to schedule the post or publish it now')

class UpdateScheduledMetaBlogPost(BaseModel):
    post_id: str = Field(..., description = 'The post id')
    content: str = Field(..., description = 'The post content')
    time: str = Field(..., description = 'The schedule time')
    date: str = Field(..., description = 'The schedule day')
    time_zone: str = Field(..., description = 'The schedule time zone')