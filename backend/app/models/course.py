from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.database import Base


class Course(Base):
    __tablename__ = "courses"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(String(2000), default="")
    machine_id = Column(Integer, ForeignKey("machines.id", ondelete="SET NULL"), nullable=True)
    machine_part_id = Column(Integer, ForeignKey("machine_parts.id", ondelete="SET NULL"), nullable=True)
    course_type = Column(String(50), default="formacion")
    # Types: formacion, informativo
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    machine = relationship("Machine", back_populates="courses")
    machine_part = relationship("MachinePart", back_populates="courses")
    contents = relationship("CourseContent", back_populates="course", cascade="all, delete-orphan")
    exams = relationship("Exam", back_populates="course", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Course {self.title} ({self.course_type})>"


class CourseContent(Base):
    __tablename__ = "course_contents"

    id = Column(Integer, primary_key=True, index=True)
    course_id = Column(Integer, ForeignKey("courses.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(255), nullable=False)
    content_text = Column(String(10000), default="")
    position = Column(Integer, default=0)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    course = relationship("Course", back_populates="contents")
    files = relationship("FileAttachment", back_populates="course_content")

    def __repr__(self):
        return f"<CourseContent {self.title}>"
