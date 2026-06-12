from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class MachinePartBase(BaseModel):
    name: str
    description: str = ""
    position: int = 0


class MachinePartCreate(MachinePartBase):
    pass


class MachinePartUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    position: Optional[int] = None


class MachinePartResponse(MachinePartBase):
    id: int
    machine_id: int
    created_at: datetime
    course_count: int = 0
    file_count: int = 0

    class Config:
        from_attributes = True


class MachineBase(BaseModel):
    name: str
    model: str = ""
    serial_number: str = ""
    manufacturer: str = ""
    description: str = ""


class MachineCreate(MachineBase):
    project_id: Optional[int] = None


class MachineUpdate(BaseModel):
    name: Optional[str] = None
    model: Optional[str] = None
    serial_number: Optional[str] = None
    manufacturer: Optional[str] = None
    description: Optional[str] = None
    project_id: Optional[int] = None


class MachineResponse(MachineBase):
    id: int
    project_id: Optional[int] = None
    created_at: datetime
    parts: List[MachinePartResponse] = []
    course_count: int = 0
    maintenance_count: int = 0

    class Config:
        from_attributes = True
