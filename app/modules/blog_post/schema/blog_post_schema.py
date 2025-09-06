from dataclasses import dataclass
from enum import Enum
from pydantic import BaseModel, Field, HttpUrl, validator
from typing import List, Dict, Optional

class Action(BaseModel):
    title: str
    link: HttpUrl

class PostDetailsType(str, Enum):
    ALT = 'alt'
    CAPTION = 'caption'
    DESCRIPTION = 'description'
    EXCERPT = 'excerpt'
    IMAGE_IDEA = 'image idea'
    SLUG = 'slug'
    SEO_TITLE = 'seo_title'
    META_DESCRIPTION = 'meta_description'

class Audience(str, Enum):
    GENERAL = 'general'
    MOTHER_WITH_YOUNG_CHILDREN = 'mother with young children'
    ELDERLY_INDIVIDUALS = 'elderly individuals'  
    STUDENTS = 'students'

class Emotions(str, Enum):
    JOY_AND_HAPPINESS = 'joy and happiness'
    FEAR_AND_CONCERNS = 'fear and concerns'
    HOPE_AND_INSPIRATION = 'hope and inspiration'
    EMPATHY_AND_COMPASSION = 'empathy and compassion'

class Goal(str, Enum):
    EDUCATING_THE_AUDIENCE = 'educating the audience'
    ENGAGING_THE_AUDIENCE ='engaging the audience'

class ImageType(str, Enum):
    BANNER = 'banner'
    THUMBNAIL ='thumbnail'
    INLINE ='inline'
    NEW ='new'

class BlogPost(BaseModel):
    assistant_id: str = Field(..., description = 'Assistant id of the blog post')
    created_by: str = Field(..., description = 'Created by name')
    subject: str = Field(..., description = 'Subject of the blog post')
    keyword: str = Field(..., description = 'Keyword for the blog post')
    actions: Optional[List[Action]] = Field(default_factory=list, description='List of actions with titles and links')
    words: str = Field(..., description = 'Word range for the blog post (e.g., "1000-2000")')
    sentences: str = Field(..., description = 'Number of sentences per paragraph')
    excerpt: Optional[bool] = Field(False, description = 'EXCERPT for main post')
    image: Optional[bool] = Field(False, description = 'Image for main post')
    alt: Optional[bool] = Field(False, description = 'Alt for main post')
    caption: Optional[bool] = Field(False, description = 'Caption for main post')
    description: Optional[bool] = Field(False, description = 'Description for main post')
    audience: Audience = Field(..., description = 'Target audience')
    emotions: Emotions = Field(..., description = 'Audiences emotions when read the post')
    goal: Goal = Field(..., description = 'The goal of the post')
    slug: Optional[bool] = Field(..., description = 'The fragment of a websites URL appearing after the domain name')
    seo_title: Optional[bool] = Field(..., description = 'The words that appear in the header of a page, or as the SEO title tag in HTML')
    meta_description: Optional[bool] = Field(..., description = 'Short snippet of text that appears in search engine results pages (SERPs) below the page title.')
    # add_logo: Optional[bool] = Field(False, description = 'Add logo to the images or not')

    @validator('words')
    def validate_word_range(cls, value):
        try:
            lower, upper = map(int, value.split('-'))
            if not (1000 <= lower <= 3000 and 1000 <= upper <= 4000):
                raise ValueError('Invalid word range. Must be between 1000 and 2000.')
        except ValueError:
            raise ValueError('Invalid word range format. Use "1000-2000".')
        return value

    @validator('sentences')
    def validate_sentence_range(cls, value):
        try:
            lower, upper = map(int, value.split('-'))
            if not (4 <= lower <= 10 and 6 <= upper <= 12):
                raise ValueError('Invalid word range. Must be between 4 and 8.')
        except ValueError:
            raise ValueError('Invalid word range format. Use "4-5".')
        return value

class BlogPostResponse(BaseModel):
    post: str = Field(..., description = 'The main post')
    image_idea: Optional[str] = Field(description = 'Image idea for main post')
    alt: Optional[str] = Field(description = 'Alt for main post')
    caption: Optional[str] = Field(description = 'Caption for main post')
    description: Optional[str] = Field(description = 'Description for main post')
    excerpt: Optional[str] = Field(description = 'EXCERPT for main post')
    slug: Optional[str] = Field(..., description = 'The fragment of a websites URL appearing after the domain name')
    seo_title: Optional[str] = Field(..., description = 'The words that appear in the header of a page, or as the SEO title tag in HTML')
    meta_description: Optional[str] = Field(..., description = 'Short snippet of text that appears in search engine results pages (SERPs) below the page title.')

class UpdateBlogPost(BaseModel):
    text: str = Field(..., description = 'The text that user want to edit from the main post')
    # section_number: int = Field(..., description = 'Section number for the text that user want to edit')
    post_id: str = Field(..., description = 'Post id')
    requirements: Optional[str] = Field(default = None, description = 'The requirements that user want to add while edit text from the main post')
    user_name: str = Field(..., description = 'Created by name')

class AddSection(BaseModel):
    header: Optional[str] = Field(default = None, description = 'The header of section that user want to add to the main post')
    pre_section_number: Optional[int] = Field(default = None, description = 'Previous section number for the text that user want to edit')
    post_id: str = Field(..., description = 'Post id')
    requirements: Optional[str] = Field(default = None, description = 'The requirements that user want to add while edit text from the main post')
    user_name: str = Field(..., description = 'Created by name')

class UpdateSectionHeader(BaseModel):
    # section: str = Field(..., description = 'Section which user want to change the header')
    # section_number: int = Field(..., description = 'Section number of the header that user want to edit')
    section_header: str = Field(..., description = 'Section header which user want to change the header')
    post_id: str = Field(..., description = 'Post id')
    requirements: Optional[str] = Field(default = None, description = 'The requirements that user want to add while edit text from the main post')

class PostDetailsUpdateResult(BaseModel):
    field: PostDetailsType
    value: str

class UpdateImage(BaseModel):
    post_id: str = Field(..., description = 'Post id')
    image_type: ImageType = Field(..., description = 'Image type that user want to update')
    user_name: str = Field(..., description = 'Created by name')

class UpdateImages(BaseModel):
    post_id: str = Field(..., description = 'Post id')
    user_name: str = Field(..., description = 'Created by name')

class updateBlogPost(BaseModel):
    post_id: str = Field(..., description = 'Post id')
    alt: Optional[str] = Field(description = 'Alt for main post')
    caption: Optional[str] = Field(description = 'Caption for main post')
    description: Optional[str] = Field(description = 'Description for main post')
    excerpt: Optional[str] = Field(description = 'EXCERPT for main post')
    edited_post: Optional[str] = Field(description = 'Post')
    slug: Optional[str] = Field(..., description = 'The fragment of a websites URL appearing after the domain name')
    seo_title: Optional[str] = Field(..., description = 'The words that appear in the header of a page, or as the SEO title tag in HTML')
    meta_description: Optional[str] = Field(..., description = 'Short snippet of text that appears in search engine results pages (SERPs) below the page title.')