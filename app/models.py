from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum

class MessageRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"
    TOOL = "tool"

class SessionStatus(str, Enum):
    ACTIVE = "active"
    WAITING_USER = "waiting_user"
    COMPLETED = "completed"

class ResponseType(str, Enum):
    RESULT = "result"
    QUESTION = "question"

class Message(BaseModel):
    role: MessageRole
    content: str
    timestamp: datetime
    tool: Optional[str] = None
    tool_input: Optional[Dict[str, Any]] = None
    tool_output: Optional[Dict[str, Any]] = None

class TaskRequest(BaseModel):
    task: str

class ResponseRequest(BaseModel):
    answer: str

class TaskResponse(BaseModel):
    type: ResponseType
    content: str
    session_id: str

class Session(BaseModel):
    session_id: str
    messages: List[Message]
    status: SessionStatus
    created_at: datetime
    last_updated: datetime

class SessionSummary(BaseModel):
    session_id: str
    last_message: str
    status: SessionStatus
    last_updated: datetime

class ToolResult(BaseModel):
    success: bool
    output: Optional[str] = None
    error: Optional[str] = None
    type: Optional[str] = None