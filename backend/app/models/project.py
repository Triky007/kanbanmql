from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Table
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.database import Base


# Many-to-many: projects <-> technicians (users with role tecnico)
project_technicians = Table(
    "project_technicians",
    Base.metadata,
    Column("project_id", Integer, ForeignKey("projects.id", ondelete="CASCADE"), primary_key=True),
    Column("user_id", Integer, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
)


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(String(2000), default="")
    client_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    location = Column(String(500), default="")
    machine_type = Column(String(255), default="")
    status = Column(String(50), default="activo")
    # Status: activo, completado, pausado
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    # Relationships
    client = relationship("User", back_populates="owned_projects", foreign_keys=[client_id])
    tasks = relationship("Task", back_populates="project", cascade="all, delete-orphan")
    machines = relationship("Machine", back_populates="project", cascade="all, delete-orphan")
    technicians = relationship("User", secondary=project_technicians, backref="assigned_projects")

    def __repr__(self):
        return f"<Project {self.name}>"
