from datetime import datetime
from typing import Dict
from pydantic import BaseModel, Field

class ThreadResponse(BaseModel):
    id: str = Field(..., description = 'ID of the thread')
    object: str = Field('thread', description = 'Type of the object')
    created_at: datetime = Field(..., description = 'Timestamp of creation')
    metadata: Dict = Field(..., description = 'Metadata details')