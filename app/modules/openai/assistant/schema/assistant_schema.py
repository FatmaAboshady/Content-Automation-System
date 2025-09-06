from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional

from pydantic import BaseModel, Field, validator

class Model(str, Enum):
    GPT_3 = 'gpt-3.5-turbo'
    GPT_3_TURBO_1106 = 'gpt-3.5-turbo-1106'
    GPT_4 = 'gpt-4'
    GPT_4_TURBO = 'gpt-4-turbo'

class Assistant(BaseModel):
    name: str = Field(..., description = 'Assistant name')
    instructions: str = Field(..., description = 'Assistant instructions')
    model: Model = Field(..., description = 'Assistant model')

class Tool(BaseModel):
    type: str = Field(..., description = 'Tool type of the created assistant')

class AssistantResponse(BaseModel):
    id: str = Field(..., description = 'ID of the created assistant')
    object: str = Field('assistant', description = 'Determine that this response belongs to assistant')
    created_at: datetime = Field(..., description = 'Timestamp of creation')
    name: str = Field(..., description = 'Name of the created assistant')
    description: Optional[str] = Field(description = 'Description of the created assistant')
    model: Model = Field(..., description = 'Model of the created assistant')
    instructions: str = Field(..., description = 'Instructions of the created assistant')
    tools: List[Tool] = Field(..., description = 'Tools of the created assistant')
    file_ids: List[str] = Field(..., description = 'Instructions of the created assistant')
    metadata: Dict = Field(..., description = 'Instructions of the created assistant')

class AssistantsResponse(BaseModel):
    object: str = Field(..., description = 'Type of the object')
    data: List[AssistantResponse] = Field(..., description = 'List of assistant data')
    first_id: str = Field(..., description = 'ID of the first assistant in the list')
    last_id: str = Field(..., description = 'ID of the last assistant in the list')
    has_more: bool = Field(..., description = 'Indicator whether there are more assistants')