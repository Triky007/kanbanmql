from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models.user import User
from app.models.machine import Machine, MachinePart
from app.schemas.machine import (
    MachineCreate, MachineUpdate, MachineResponse,
    MachinePartCreate, MachinePartUpdate, MachinePartResponse,
)
from app.services.auth_service import get_current_user
from app.services.rbac import role_required

router = APIRouter(prefix="/api/machines", tags=["Máquinas"])


@router.get("", response_model=List[MachineResponse])
def list_machines(
    project_id: int = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all machines, optionally filtered by project."""
    query = db.query(Machine)
    if project_id:
        query = query.filter(Machine.project_id == project_id)
    
    machines = query.order_by(Machine.created_at.desc()).all()
    
    result = []
    for machine in machines:
        from app.models.course import Course
        from app.models.maintenance import Maintenance
        course_count = db.query(Course).filter(Course.machine_id == machine.id).count()
        maintenance_count = db.query(Maintenance).filter(Maintenance.machine_id == machine.id).count()
        
        parts_response = []
        for part in machine.parts:
            part_course_count = db.query(Course).filter(Course.machine_part_id == part.id).count()
            from app.models.file import FileAttachment
            part_file_count = db.query(FileAttachment).filter(FileAttachment.machine_part_id == part.id).count()
            parts_response.append(MachinePartResponse(
                id=part.id,
                machine_id=part.machine_id,
                name=part.name,
                description=part.description,
                position=part.position,
                created_at=part.created_at,
                course_count=part_course_count,
                file_count=part_file_count,
            ))
        
        result.append(MachineResponse(
            id=machine.id,
            name=machine.name,
            model=machine.model,
            serial_number=machine.serial_number,
            manufacturer=machine.manufacturer,
            description=machine.description,
            project_id=machine.project_id,
            created_at=machine.created_at,
            parts=parts_response,
            course_count=course_count,
            maintenance_count=maintenance_count,
        ))
    
    return result


@router.post("", response_model=MachineResponse, status_code=status.HTTP_201_CREATED)
def create_machine(
    machine_data: MachineCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(role_required(["admin", "direccion"])),
):
    """Create a machine. Admin and direccion only."""
    machine = Machine(**machine_data.model_dump())
    db.add(machine)
    db.commit()
    db.refresh(machine)
    return MachineResponse(
        id=machine.id, name=machine.name, model=machine.model,
        serial_number=machine.serial_number, manufacturer=machine.manufacturer,
        description=machine.description, project_id=machine.project_id,
        created_at=machine.created_at, parts=[], course_count=0, maintenance_count=0,
    )


@router.get("/{machine_id}", response_model=MachineResponse)
def get_machine(
    machine_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get machine details with parts."""
    machine = db.query(Machine).filter(Machine.id == machine_id).first()
    if not machine:
        raise HTTPException(status_code=404, detail="Máquina no encontrada")
    
    from app.models.course import Course
    from app.models.maintenance import Maintenance
    course_count = db.query(Course).filter(Course.machine_id == machine.id).count()
    maintenance_count = db.query(Maintenance).filter(Maintenance.machine_id == machine.id).count()
    
    parts_response = []
    for part in sorted(machine.parts, key=lambda p: p.position):
        part_course_count = db.query(Course).filter(Course.machine_part_id == part.id).count()
        from app.models.file import FileAttachment
        part_file_count = db.query(FileAttachment).filter(FileAttachment.machine_part_id == part.id).count()
        parts_response.append(MachinePartResponse(
            id=part.id, machine_id=part.machine_id, name=part.name,
            description=part.description, position=part.position,
            created_at=part.created_at, course_count=part_course_count, file_count=part_file_count,
        ))
    
    return MachineResponse(
        id=machine.id, name=machine.name, model=machine.model,
        serial_number=machine.serial_number, manufacturer=machine.manufacturer,
        description=machine.description, project_id=machine.project_id,
        created_at=machine.created_at, parts=parts_response,
        course_count=course_count, maintenance_count=maintenance_count,
    )


@router.put("/{machine_id}", response_model=MachineResponse)
def update_machine(
    machine_id: int,
    machine_data: MachineUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(role_required(["admin", "direccion"])),
):
    """Update a machine. Admin and direccion only."""
    machine = db.query(Machine).filter(Machine.id == machine_id).first()
    if not machine:
        raise HTTPException(status_code=404, detail="Máquina no encontrada")
    
    update_data = machine_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(machine, key, value)
    
    db.commit()
    db.refresh(machine)
    return get_machine(machine_id, db, current_user)


@router.post("/{machine_id}/parts", response_model=MachinePartResponse, status_code=status.HTTP_201_CREATED)
def create_machine_part(
    machine_id: int,
    part_data: MachinePartCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(role_required(["admin", "direccion"])),
):
    """Add a part to a machine. Admin and direccion only."""
    machine = db.query(Machine).filter(Machine.id == machine_id).first()
    if not machine:
        raise HTTPException(status_code=404, detail="Máquina no encontrada")
    
    part = MachinePart(
        machine_id=machine_id,
        name=part_data.name,
        description=part_data.description,
        position=part_data.position,
    )
    db.add(part)
    db.commit()
    db.refresh(part)
    return MachinePartResponse(
        id=part.id, machine_id=part.machine_id, name=part.name,
        description=part.description, position=part.position,
        created_at=part.created_at, course_count=0, file_count=0,
    )


@router.put("/parts/{part_id}", response_model=MachinePartResponse)
def update_machine_part(
    part_id: int,
    part_data: MachinePartUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(role_required(["admin", "direccion"])),
):
    """Update a machine part. Admin and direccion only."""
    part = db.query(MachinePart).filter(MachinePart.id == part_id).first()
    if not part:
        raise HTTPException(status_code=404, detail="Parte no encontrada")
    
    update_data = part_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(part, key, value)
    
    db.commit()
    db.refresh(part)
    return MachinePartResponse(
        id=part.id, machine_id=part.machine_id, name=part.name,
        description=part.description, position=part.position,
        created_at=part.created_at, course_count=0, file_count=0,
    )
