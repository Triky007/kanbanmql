from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload
from typing import List
from app.database import get_db
from app.models.user import User
from app.models.project import Project, project_technicians
from app.models.task import Task
from app.schemas.project import (
    ProjectCreate, ProjectUpdate, ProjectResponse,
    ProjectListResponse, AssignTechnicians,
)
from app.schemas.user import UserBrief
from app.services.auth_service import get_current_user
from app.services.rbac import role_required, get_project_with_access

router = APIRouter(prefix="/api/projects", tags=["Proyectos"])


@router.get("", response_model=List[ProjectListResponse])
def list_projects(
    status_filter: str = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List projects filtered by user role."""
    query = db.query(Project).options(
        joinedload(Project.client),
        joinedload(Project.technicians),
    )
    
    # Filter by role
    if current_user.role in ["admin", "direccion"]:
        pass  # See all
    elif current_user.role == "cliente":
        query = query.filter(Project.client_id == current_user.id)
    elif current_user.role in ["tecnico", "operario"]:
        query = query.filter(
            Project.technicians.any(User.id == current_user.id)
        )
    
    if status_filter:
        query = query.filter(Project.status == status_filter)
    
    projects = query.order_by(Project.created_at.desc()).all()
    
    # Add task counts
    result = []
    for project in projects:
        task_count = db.query(Task).filter(Task.project_id == project.id).count()
        completed_count = db.query(Task).filter(
            Task.project_id == project.id, Task.column == "completado"
        ).count()
        
        result.append(ProjectListResponse(
            id=project.id,
            name=project.name,
            description=project.description,
            location=project.location,
            status=project.status,
            client=UserBrief.model_validate(project.client) if project.client else None,
            technicians=[UserBrief.model_validate(t) for t in project.technicians],
            task_count=task_count,
            completed_count=completed_count,
            created_at=project.created_at,
        ))
    
    return result


@router.post("", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
def create_project(
    project_data: ProjectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(role_required(["admin", "direccion"])),
):
    """Create a new project. Admin and direccion only."""
    project = Project(
        name=project_data.name,
        description=project_data.description,
        client_id=project_data.client_id,
        location=project_data.location,
        machine_type=project_data.machine_type,
    )
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


@router.get("/{project_id}", response_model=ProjectResponse)
def get_project(
    project: Project = Depends(get_project_with_access),
    db: Session = Depends(get_db),
):
    """Get project details with access check."""
    task_count = db.query(Task).filter(Task.project_id == project.id).count()
    completed_count = db.query(Task).filter(
        Task.project_id == project.id, Task.column == "completado"
    ).count()
    
    project.task_count = task_count
    project.completed_count = completed_count
    return project


@router.put("/{project_id}", response_model=ProjectResponse)
def update_project(
    project_data: ProjectUpdate,
    project: Project = Depends(get_project_with_access),
    db: Session = Depends(get_db),
    current_user: User = Depends(role_required(["admin", "direccion"])),
):
    """Update a project. Admin and direccion only."""
    if project_data.name is not None:
        project.name = project_data.name
    if project_data.description is not None:
        project.description = project_data.description
    if project_data.location is not None:
        project.location = project_data.location
    if project_data.machine_type is not None:
        project.machine_type = project_data.machine_type
    if project_data.status is not None:
        project.status = project_data.status
    if project_data.client_id is not None:
        project.client_id = project_data.client_id
    
    db.commit()
    db.refresh(project)
    return project


@router.post("/{project_id}/technicians", response_model=ProjectResponse)
def assign_technicians(
    project_id: int,
    data: AssignTechnicians,
    db: Session = Depends(get_db),
    current_user: User = Depends(role_required(["admin", "direccion"])),
):
    """Assign technicians/operarios to a project."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Proyecto no encontrado")
    
    # Get valid users (tecnicos and operarios)
    users = db.query(User).filter(
        User.id.in_(data.technician_ids),
        User.role.in_(["tecnico", "operario"]),
        User.is_active == True,
    ).all()
    
    project.technicians = users
    db.commit()
    db.refresh(project)
    return project


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(role_required(["admin"])),
):
    """Delete a project and all its tasks. Admin only."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Proyecto no encontrado")
    
    from app.models.task import Task, Comment, TaskTechnician
    from app.models.file import FileAttachment
    
    # Get all task IDs for this project
    task_ids = [t.id for t in db.query(Task.id).filter(Task.project_id == project_id).all()]
    
    if task_ids:
        # Delete comments, files, and technician assignments for all tasks
        db.query(Comment).filter(Comment.task_id.in_(task_ids)).delete(synchronize_session=False)
        db.query(FileAttachment).filter(FileAttachment.task_id.in_(task_ids)).delete(synchronize_session=False)
        db.query(TaskTechnician).filter(TaskTechnician.task_id.in_(task_ids)).delete(synchronize_session=False)
        # Delete tasks
        db.query(Task).filter(Task.project_id == project_id).delete(synchronize_session=False)
    
    # Clear project technicians
    project.technicians = []
    db.flush()
    
    db.delete(project)
    db.commit()
    return None
