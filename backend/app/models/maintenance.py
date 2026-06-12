from sqlalchemy import Column, Integer, String, DateTime, Date, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.database import Base


class Maintenance(Base):
    __tablename__ = "maintenances"

    id = Column(Integer, primary_key=True, index=True)
    machine_id = Column(Integer, ForeignKey("machines.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(String(2000), default="")
    frequency = Column(String(50), default="unico")
    # Frequency: diario, semanal, mensual, trimestral, anual, unico
    next_due = Column(Date, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    machine = relationship("Machine", back_populates="maintenances")
    logs = relationship("MaintenanceLog", back_populates="maintenance", cascade="all, delete-orphan")
    files = relationship("FileAttachment", back_populates="maintenance")

    def __repr__(self):
        return f"<Maintenance {self.title} ({self.frequency})>"


class MaintenanceLog(Base):
    __tablename__ = "maintenance_logs"

    id = Column(Integer, primary_key=True, index=True)
    maintenance_id = Column(Integer, ForeignKey("maintenances.id", ondelete="CASCADE"), nullable=False)
    performed_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    notes = Column(String(2000), default="")
    performed_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    maintenance = relationship("Maintenance", back_populates="logs")
    performed_by_user = relationship("User", back_populates="maintenance_logs")

    def __repr__(self):
        return f"<MaintenanceLog {self.maintenance_id} by {self.performed_by}>"
