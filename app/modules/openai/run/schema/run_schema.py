from datetime import datetime
from typing import List, Optional, Union
from pydantic import BaseModel, Field

class Run(BaseModel):
    thread_id: str = Field(..., description = 'Thread ID')
    assistant_id: str = Field(..., description = 'Assistant ID')

class RunWithThread(BaseModel):
    assistant_id: str = Field(..., description = 'Assistant ID')
    content: Union[str, object]
class RunStep(BaseModel):
    thread_id: str = Field(..., description = 'Thread ID')
    run_id: str = Field(..., description = 'Run ID')

class Tool(BaseModel):
    type: str = Field(..., description = 'Tool type of the thread run')

class RunResponse(BaseModel):
    id: str = Field(..., description = 'ID of the thread run')
    object: str = Field('thread.run', description = 'Type of the object')
    created_at: datetime = Field(..., description = 'Timestamp of creation')
    assistant_id: str = Field(..., description = 'ID of the associated assistant')
    thread_id: str = Field(..., description = 'ID of the associated thread')
    status: str = Field(..., description = 'Status of the thread run (e.g., "queued")')
    started_at: datetime = Field(..., description = 'Timestamp when the thread run started')
    expires_at: Optional[datetime] = Field(None, description = 'Timestamp when the thread run expires')
    cancelled_at: Optional[datetime] = Field(None, description = 'Timestamp when the thread run was cancelled')
    failed_at: Optional[datetime] = Field(None, description = 'Timestamp when the thread run failed')
    completed_at: Optional[datetime] = Field(None, description = 'Timestamp when the thread run completed')
    last_error: Optional[str] = Field(None, description = 'Last error message, if any')
    model: str = Field(..., description = 'Model associated with the thread run')
    instructions: Optional[str] = Field(None, description = 'Instructions for the thread run')
    tools: List[Tool] = Field(..., description = 'List of tools associated with the thread run')
    file_ids: List[str] = Field(..., description = 'List of file IDs associated with the thread run')
    metadata: dict = Field({}, description = 'Metadata associated with the thread run')

class StepDetailsMessageCreation(BaseModel):
    type: str = Field('message_creation', description = 'Type of the step details')
    message_id: str = Field(..., description = 'ID of the created message')

class StepDetails(BaseModel):
    type: str = Field(..., description = 'Type of the step')
    message_creation: Optional[StepDetailsMessageCreation] = Field(None, description = 'Details of the message creation step')

class RunStepResponse(BaseModel):
    id: str = Field(..., description = 'ID of the thread run step')
    object: str = Field('thread.run.step', description = 'Type of the object')
    created_at: datetime = Field(..., description = 'Timestamp of creation')
    run_id: str = Field(..., description = 'ID of the associated thread run')
    assistant_id: str = Field(..., description = 'ID of the associated assistant')
    thread_id: str = Field(..., description = 'ID of the associated thread')
    type: str = Field(..., description = 'Type of the step (e.g., "message_creation")')
    status: str = Field(..., description = 'Status of the step (e.g., "completed")')
    cancelled_at: Optional[datetime] = Field(None, description = 'Timestamp when the step was cancelled')
    completed_at: Optional[datetime] = Field(None, description = 'Timestamp when the step was completed')
    expired_at: Optional[datetime] = Field(None, description = 'Timestamp when the step expired')
    failed_at: Optional[datetime] = Field(None, description = 'Timestamp when the step failed')
    last_error: Optional[str] = Field(None, description = 'Last error message, if any')
    step_details: StepDetails = Field(..., description = 'Details of the step')

class RunsResponse(BaseModel):
    id: str = Field(..., description = 'ID of the thread run step')
    object: str = Field('list', description = 'Type of the object')
    data: List[RunStepResponse] = Field(..., description = 'List of thread run steps')
    first_id: str = Field(..., description = 'ID of the first step')
    last_id: str = Field(..., description = 'ID of the last step')
    has_more: bool = Field(..., description = 'Flag indicating if there are more steps')
