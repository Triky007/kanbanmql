from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.database import Base


class FileAttachment(Base):
    __tablename__ = "file_attachments"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    filepath = Column(String(500), nullable=False)
    original_name = Column(String(255), nullable=False)
    file_type = Column(String(50), default="document")
    # Types: image, document, manual
    file_size = Column(Integer, default=0)  # Size in bytes

    # Foreign keys — only one should be set per attachment
    uploaded_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    task_id = Column(Integer, ForeignKey("tasks.id", ondelete="SET NULL"), nullable=True)
    machine_id = Column(Integer, ForeignKey("machines.id", ondelete="SET NULL"), nullable=True)
    machine_part_id = Column(Integer, ForeignKey("machine_parts.id", ondelete="SET NULL"), nullable=True)
    course_content_id = Column(Integer, ForeignKey("course_contents.id", ondelete="SET NULL"), nullable=True)
    maintenance_id = Column(Integer, ForeignKey("maintenances.id", ondelete="SET NULL"), nullable=True)

    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    uploader = relationship("User", back_populates="uploaded_files")
    task = relationship("Task", back_populates="files")
    machine = relationship("Machine", back_populates="files")
    machine_part = relationship("MachinePart", back_populates="files")
    course_content = relationship("CourseContent", back_populates="files")
    maintenance = relationship("Maintenance", back_populates="files")

    def __repr__(self):
        return f"<FileAttachment {self.original_name}>"
