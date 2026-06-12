from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    full_name = Column(String(255), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(50), nullable=False, default="cliente")
    # Roles: admin, direccion, tecnico, cliente, operario
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    owned_projects = relationship("Project", back_populates="client", foreign_keys="Project.client_id")
    comments = relationship("Comment", back_populates="author")
    exam_attempts = relationship("ExamAttempt", back_populates="user")
    maintenance_logs = relationship("MaintenanceLog", back_populates="performed_by_user")
    uploaded_files = relationship("FileAttachment", back_populates="uploader")

    def __repr__(self):
        return f"<User {self.email} ({self.role})>"
