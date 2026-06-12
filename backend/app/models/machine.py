from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.database import Base


class Machine(Base):
    __tablename__ = "machines"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    model = Column(String(255), default="")
    serial_number = Column(String(255), default="")
    manufacturer = Column(String(255), default="")
    description = Column(String(2000), default="")
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    project = relationship("Project", back_populates="machines")
    parts = relationship("MachinePart", back_populates="machine", cascade="all, delete-orphan")
    courses = relationship("Course", back_populates="machine")
    maintenances = relationship("Maintenance", back_populates="machine", cascade="all, delete-orphan")
    files = relationship("FileAttachment", back_populates="machine")

    def __repr__(self):
        return f"<Machine {self.name} ({self.model})>"


class MachinePart(Base):
    __tablename__ = "machine_parts"

    id = Column(Integer, primary_key=True, index=True)
    machine_id = Column(Integer, ForeignKey("machines.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(String(2000), default="")
    position = Column(Integer, default=0)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    machine = relationship("Machine", back_populates="parts")
    courses = relationship("Course", back_populates="machine_part")
    files = relationship("FileAttachment", back_populates="machine_part")

    def __repr__(self):
        return f"<MachinePart {self.name}>"
