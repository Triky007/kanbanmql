from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime, date
from app.schemas.user import UserBrief


class MaintenanceLogBase(BaseModel):
    notes: str = ""


class MaintenanceLogCreate(MaintenanceLogBase):
    pass


class MaintenanceLogResponse(MaintenanceLogBase):
    id: int
    maintenance_id: int
    performed_by: int
    performed_at: datetime
    performed_by_user: Optional[UserBrief] = None

    class Config:
        from_attributes = True


class MaintenanceBase(BaseModel):
    title: str
    description: str = ""
    frequency: str = "unico"
    next_due: Optional[date] = None


class MaintenanceCreate(MaintenanceBase):
    pass


class MaintenanceUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    frequency: Optional[str] = None
    next_due: Optional[date] = None


class MaintenanceResponse(MaintenanceBase):
    id: int
    machine_id: int
    created_at: datetime
    logs: List[MaintenanceLogResponse] = []
    file_count: int = 0

    class Config:
        from_attributes = True
