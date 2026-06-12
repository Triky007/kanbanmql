from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload
from typing import List
from app.database import get_db
from app.models.user import User
from app.models.maintenance import Maintenance, MaintenanceLog
from app.schemas.maintenance import (
    MaintenanceCreate, MaintenanceUpdate, MaintenanceResponse,
    MaintenanceLogCreate, MaintenanceLogResponse,
)
from app.schemas.user import UserBrief
from app.services.auth_service import get_current_user
from app.services.rbac import role_required

router = APIRouter(tags=["Mantenimientos"])


@router.get("/api/machines/{machine_id}/maintenance", response_model=List[MaintenanceResponse])
def list_maintenance(
    machine_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List maintenance tasks for a machine."""
    maintenances = db.query(Maintenance).filter(
        Maintenance.machine_id == machine_id
    ).order_by(Maintenance.next_due.asc().nullslast()).all()
    
    result = []
    for m in maintenances:
        logs = db.query(MaintenanceLog).filter(
            MaintenanceLog.maintenance_id == m.id
        ).options(joinedload(MaintenanceLog.performed_by_user)).order_by(
            MaintenanceLog.performed_at.desc()
        ).all()
        
        from app.models.file import FileAttachment
        file_count = db.query(FileAttachment).filter(FileAttachment.maintenance_id == m.id).count()
        
        log_responses = [MaintenanceLogResponse(
            id=log.id, maintenance_id=log.maintenance_id,
            performed_by=log.performed_by, notes=log.notes,
            performed_at=log.performed_at,
            performed_by_user=UserBrief.model_validate(log.performed_by_user) if log.performed_by_user else None,
        ) for log in logs]
        
        result.append(MaintenanceResponse(
            id=m.id, machine_id=m.machine_id, title=m.title,
            description=m.description, frequency=m.frequency,
            next_due=m.next_due, created_at=m.created_at,
            logs=log_responses, file_count=file_count,
        ))
    
    return result


@router.post("/api/machines/{machine_id}/maintenance", response_model=MaintenanceResponse, status_code=status.HTTP_201_CREATED)
def create_maintenance(
    machine_id: int,
    data: MaintenanceCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(role_required(["admin", "direccion", "tecnico"])),
):
    """Create a maintenance task for a machine."""
    from app.models.machine import Machine
    machine = db.query(Machine).filter(Machine.id == machine_id).first()
    if not machine:
        raise HTTPException(status_code=404, detail="Máquina no encontrada")
    
    maintenance = Maintenance(
        machine_id=machine_id,
        title=data.title,
        description=data.description,
        frequency=data.frequency,
        next_due=data.next_due,
    )
    db.add(maintenance)
    db.commit()
    db.refresh(maintenance)
    return MaintenanceResponse(
        id=maintenance.id, machine_id=maintenance.machine_id,
        title=maintenance.title, description=maintenance.description,
        frequency=maintenance.frequency, next_due=maintenance.next_due,
        created_at=maintenance.created_at, logs=[], file_count=0,
    )


@router.put("/api/maintenance/{maintenance_id}", response_model=MaintenanceResponse)
def update_maintenance(
    maintenance_id: int,
    data: MaintenanceUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(role_required(["admin", "direccion", "tecnico"])),
):
    """Update a maintenance task."""
    maintenance = db.query(Maintenance).filter(Maintenance.id == maintenance_id).first()
    if not maintenance:
        raise HTTPException(status_code=404, detail="Mantenimiento no encontrado")
    
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(maintenance, key, value)
    
    db.commit()
    db.refresh(maintenance)
    return list_maintenance(maintenance.machine_id, db, current_user)[0]


@router.post("/api/maintenance/{maintenance_id}/log", response_model=MaintenanceLogResponse, status_code=status.HTTP_201_CREATED)
def log_maintenance(
    maintenance_id: int,
    data: MaintenanceLogCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(role_required(["admin", "direccion", "tecnico"])),
):
    """Log a maintenance action performed."""
    maintenance = db.query(Maintenance).filter(Maintenance.id == maintenance_id).first()
    if not maintenance:
        raise HTTPException(status_code=404, detail="Mantenimiento no encontrado")
    
    log = MaintenanceLog(
        maintenance_id=maintenance_id,
        performed_by=current_user.id,
        notes=data.notes,
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    
    return MaintenanceLogResponse(
        id=log.id, maintenance_id=log.maintenance_id,
        performed_by=log.performed_by, notes=log.notes,
        performed_at=log.performed_at,
        performed_by_user=UserBrief.model_validate(current_user),
    )


@router.get("/api/maintenance/{maintenance_id}/logs", response_model=List[MaintenanceLogResponse])
def get_maintenance_logs(
    maintenance_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get maintenance logs."""
    logs = db.query(MaintenanceLog).filter(
        MaintenanceLog.maintenance_id == maintenance_id
    ).options(
        joinedload(MaintenanceLog.performed_by_user)
    ).order_by(MaintenanceLog.performed_at.desc()).all()
    return logs
