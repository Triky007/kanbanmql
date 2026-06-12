from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from app.schemas.user import UserBrief


class TaskBase(BaseModel):
    title: str
    description: str = ""
    priority: str = "media"


class TaskCreate(TaskBase):
    column: str = "pendiente"
    technician_ids: List[int] = []


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[str] = None
    technician_ids: Optional[List[int]] = None


class TaskMove(BaseModel):
    column: str
    position: int = 0


class TaskResponse(TaskBase):
    id: int
    project_id: int
    column: str
    position: int
    created_at: datetime
    updated_at: datetime
    technicians: List[UserBrief] = []
    comment_count: int = 0
    file_count: int = 0

    class Config:
        from_attributes = True


class CommentCreate(BaseModel):
    content: str


class CommentResponse(BaseModel):
    id: int
    task_id: int
    content: str
    created_at: datetime
    author: UserBrief

    class Config:
        from_attributes = True
