
from pydantic import BaseModel, Field

class WordpressPost(BaseModel):
    image_path: str = Field(..., description = 'Image path in firestore storage')
    alt: str = Field(..., description = 'Alt for main post')
    description: str = Field(..., description = 'Description for main post')