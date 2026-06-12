from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from app.schemas.user import UserBrief


class ProjectBase(BaseModel):
    name: str
    description: str = ""
    location: str = ""
    machine_type: str = ""


class ProjectCreate(ProjectBase):
    client_id: Optional[int] = None


class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    location: Optional[str] = None
    machine_type: Optional[str] = None
    status: Optional[str] = None
    client_id: Optional[int] = None


class ProjectResponse(ProjectBase):
    id: int
    client_id: Optional[int] = None
    status: str
    created_at: datetime
    updated_at: datetime
    client: Optional[UserBrief] = None
    technicians: List[UserBrief] = []
    task_count: Optional[int] = None
    completed_count: Optional[int] = None

    class Config:
        from_attributes = True


class ProjectListResponse(BaseModel):
    id: int
    name: str
    description: str
    location: str
    status: str
    client: Optional[UserBrief] = None
    technicians: List[UserBrief] = []
    task_count: int = 0
    completed_count: int = 0
    created_at: datetime

    class Config:
        from_attributes = True


class AssignTechnicians(BaseModel):
    technician_ids: List[int]
