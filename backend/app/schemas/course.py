from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class CourseContentBase(BaseModel):
    title: str
    content_text: str = ""
    position: int = 0


class CourseContentCreate(CourseContentBase):
    pass


class CourseContentUpdate(BaseModel):
    title: Optional[str] = None
    content_text: Optional[str] = None
    position: Optional[int] = None


class CourseContentResponse(CourseContentBase):
    id: int
    course_id: int
    created_at: datetime
    file_count: int = 0

    class Config:
        from_attributes = True


class CourseBase(BaseModel):
    title: str
    description: str = ""
    course_type: str = "formacion"


class CourseCreate(CourseBase):
    machine_id: Optional[int] = None
    machine_part_id: Optional[int] = None


class CourseUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    course_type: Optional[str] = None
    machine_id: Optional[int] = None
    machine_part_id: Optional[int] = None


class CourseResponse(CourseBase):
    id: int
    machine_id: Optional[int] = None
    machine_part_id: Optional[int] = None
    created_at: datetime
    contents: List[CourseContentResponse] = []
    exam_count: int = 0

    class Config:
        from_attributes = True
