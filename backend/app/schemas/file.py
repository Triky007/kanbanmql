from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.schemas.user import UserBrief


class FileResponse(BaseModel):
    id: int
    filename: str
    original_name: str
    file_type: str
    file_size: int
    uploaded_by: int
    task_id: Optional[int] = None
    machine_id: Optional[int] = None
    machine_part_id: Optional[int] = None
    course_content_id: Optional[int] = None
    maintenance_id: Optional[int] = None
    created_at: datetime
    uploader: Optional[UserBrief] = None

    class Config:
        from_attributes = True
