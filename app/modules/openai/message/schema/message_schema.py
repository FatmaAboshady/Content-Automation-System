from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field, HttpUrl, validator

class Message(BaseModel):
    thread_id: str = Field(..., description = 'Tread ID')
    content: str = Field(..., description = 'Message content')

class MessageText(BaseModel):
    value: str
    annotations: List[str] = []

class MessageContent(BaseModel):
    type: str
    text: MessageText

class MessageResponse(BaseModel):
    id: str = Field(..., description = 'ID of the message')
    object: str = Field('thread.message', description = 'Type of the object')
    created_at: datetime = Field(..., description = 'Timestamp of creation')
    thread_id: str = Field(..., description = 'ID of the thread')
    role: str = Field(..., description = 'Role of the sender (e.g., "user")')
    content: List[MessageContent] = Field(..., description = 'List of message content')
    file_ids: List[str] = Field(..., description = 'List of file IDs')
    assistant_id: Optional[str] = Field(None, description = 'ID of the assistant, if applicable')
    run_id: Optional[str] = Field(None, description = 'ID of the run, if applicable')
    metadata: dict = Field({}, description = 'Metadata associated with the message')
    
class MessageListResponse(BaseModel):
    object: str = Field('list', description = 'Type of the object')
    data: List[MessageResponse] = Field(..., description = 'List of thread messages')
    first_id: str = Field(..., description = 'ID of the first message')
    last_id: str = Field(..., description = 'ID of the last message')
    has_more: bool = Field(..., description = 'Flag indicating if there are more messages')