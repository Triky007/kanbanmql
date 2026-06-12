from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from app.schemas.user import UserBrief


class ExamQuestionBase(BaseModel):
    question_text: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    correct_option: str  # a, b, c, d
    position: int = 0


class ExamQuestionCreate(ExamQuestionBase):
    pass


class ExamQuestionUpdate(BaseModel):
    question_text: Optional[str] = None
    option_a: Optional[str] = None
    option_b: Optional[str] = None
    option_c: Optional[str] = None
    option_d: Optional[str] = None
    correct_option: Optional[str] = None
    position: Optional[int] = None


class ExamQuestionResponse(BaseModel):
    """Response without correct_option (for exam taking)."""
    id: int
    question_text: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    position: int

    class Config:
        from_attributes = True


class ExamQuestionFullResponse(ExamQuestionBase):
    """Response with correct_option (for admin/tecnico)."""
    id: int

    class Config:
        from_attributes = True


class ExamBase(BaseModel):
    title: str
    passing_score: int = 70


class ExamCreate(ExamBase):
    course_id: int


class ExamUpdate(BaseModel):
    title: Optional[str] = None
    passing_score: Optional[int] = None


class ExamResponse(ExamBase):
    id: int
    course_id: int
    created_at: datetime
    question_count: int = 0

    class Config:
        from_attributes = True


class ExamDetailResponse(ExamBase):
    id: int
    course_id: int
    created_at: datetime
    questions: List[ExamQuestionResponse] = []

    class Config:
        from_attributes = True


class ExamSubmission(BaseModel):
    """Answers submitted by an operario."""
    answers: dict  # {question_id: "a"|"b"|"c"|"d"}


class ExamAttemptResponse(BaseModel):
    id: int
    exam_id: int
    user_id: int
    score: int
    passed: bool
    completed_at: datetime
    user: Optional[UserBrief] = None

    class Config:
        from_attributes = True
