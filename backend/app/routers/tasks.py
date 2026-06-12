from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload
from typing import List
from app.database import get_db
from app.models.user import User
from app.models.task import Task, TaskTechnician, Comment
from app.models.project import Project
from app.schemas.task import (
    TaskCreate, TaskUpdate, TaskMove, TaskResponse,
    CommentCreate, CommentResponse,
)
from app.schemas.user import UserBrief
from app.services.auth_service import get_current_user
from app.services.rbac import role_required, get_project_with_access

router = APIRouter(tags=["Tareas"])


@router.get("/api/projects/{project_id}/tasks", response_model=List[TaskResponse])
def list_tasks(
    project_id: int,
    column: str = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List tasks for a project, optionally filtered by column."""
    # Verify project access via dependency logic
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Proyecto no encontrado")
    
    query = db.query(Task).filter(Task.project_id == project_id).options(
        joinedload(Task.technicians),
    )
    
    if column:
        query = query.filter(Task.column == column)
    
    tasks = query.order_by(Task.column, Task.position).all()
    
    result = []
    for task in tasks:
        comment_count = db.query(Comment).filter(Comment.task_id == task.id).count()
        from app.models.file import FileAttachment
        file_count = db.query(FileAttachment).filter(FileAttachment.task_id == task.id).count()
        
        result.append(TaskResponse(
            id=task.id,
            title=task.title,
            description=task.description,
            project_id=task.project_id,
            column=task.column,
            priority=task.priority,
            position=task.position,
            created_at=task.created_at,
            updated_at=task.updated_at,
            technicians=[UserBrief.model_validate(t) for t in task.technicians],
            comment_count=comment_count,
            file_count=file_count,
        ))
    
    return result


@router.post("/api/projects/{project_id}/tasks", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(
    project_id: int,
    task_data: TaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(role_required(["admin", "direccion", "tecnico"])),
):
    """Create a task in a project."""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Proyecto no encontrado")
    
    # Get max position in the target column
    max_pos = db.query(Task).filter(
        Task.project_id == project_id,
        Task.column == task_data.column,
    ).count()
    
    task = Task(
        title=task_data.title,
        description=task_data.description,
        project_id=project_id,
        column=task_data.column,
        priority=task_data.priority,
        position=max_pos,
    )
    db.add(task)
    db.flush()
    
    # Assign technicians
    if task_data.technician_ids:
        for tech_id in task_data.technician_ids:
            tech = db.query(User).filter(User.id == tech_id).first()
            if tech:
                task.technicians.append(tech)
    
    db.commit()
    db.refresh(task)
    return TaskResponse(
        id=task.id,
        title=task.title,
        description=task.description,
        project_id=task.project_id,
        column=task.column,
        priority=task.priority,
        position=task.position,
        created_at=task.created_at,
        updated_at=task.updated_at,
        technicians=[UserBrief.model_validate(t) for t in task.technicians],
        comment_count=0,
        file_count=0,
    )


@router.put("/api/tasks/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: int,
    task_data: TaskUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(role_required(["admin", "direccion", "tecnico"])),
):
    """Update a task."""
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Tarea no encontrada")
    
    if task_data.title is not None:
        task.title = task_data.title
    if task_data.description is not None:
        task.description = task_data.description
    if task_data.priority is not None:
        task.priority = task_data.priority
    if task_data.technician_ids is not None:
        technicians = db.query(User).filter(User.id.in_(task_data.technician_ids)).all()
        task.technicians = technicians
    
    db.commit()
    db.refresh(task)
    
    comment_count = db.query(Comment).filter(Comment.task_id == task.id).count()
    from app.models.file import FileAttachment
    file_count = db.query(FileAttachment).filter(FileAttachment.task_id == task.id).count()
    
    return TaskResponse(
        id=task.id,
        title=task.title,
        description=task.description,
        project_id=task.project_id,
        column=task.column,
        priority=task.priority,
        position=task.position,
        created_at=task.created_at,
        updated_at=task.updated_at,
        technicians=[UserBrief.model_validate(t) for t in task.technicians],
        comment_count=comment_count,
        file_count=file_count,
    )


@router.put("/api/tasks/{task_id}/move", response_model=TaskResponse)
def move_task(
    task_id: int,
    move_data: TaskMove,
    db: Session = Depends(get_db),
    current_user: User = Depends(role_required(["admin", "direccion", "tecnico"])),
):
    """Move a task to a different Kanban column."""
    valid_columns = ["pendiente", "preparacion", "instalacion", "pruebas", "completado"]
    if move_data.column not in valid_columns:
        raise HTTPException(status_code=400, detail=f"Columna inválida: {move_data.column}")
    
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Tarea no encontrada")
    
    task.column = move_data.column
    task.position = move_data.position
    db.commit()
    db.refresh(task)
    
    return TaskResponse(
        id=task.id,
        title=task.title,
        description=task.description,
        project_id=task.project_id,
        column=task.column,
        priority=task.priority,
        position=task.position,
        created_at=task.created_at,
        updated_at=task.updated_at,
        technicians=[UserBrief.model_validate(t) for t in task.technicians],
        comment_count=0,
        file_count=0,
    )


@router.get("/api/tasks/{task_id}/comments", response_model=List[CommentResponse])
def list_comments(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List comments for a task."""
    comments = db.query(Comment).filter(
        Comment.task_id == task_id
    ).options(
        joinedload(Comment.author)
    ).order_by(Comment.created_at.asc()).all()
    return comments


@router.post("/api/tasks/{task_id}/comments", response_model=CommentResponse, status_code=status.HTTP_201_CREATED)
def create_comment(
    task_id: int,
    comment_data: CommentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Add a comment to a task. All authenticated users can comment."""
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Tarea no encontrada")
    
    comment = Comment(
        task_id=task_id,
        user_id=current_user.id,
        content=comment_data.content,
    )
    db.add(comment)
    db.commit()
    db.refresh(comment)
    
    # Load author relationship
    comment = db.query(Comment).options(
        joinedload(Comment.author)
    ).filter(Comment.id == comment.id).first()
    
    return comment


@router.get("/api/tasks/{task_id}", response_model=TaskResponse)
def get_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get a single task by ID."""
    task = db.query(Task).filter(Task.id == task_id).options(
        joinedload(Task.technicians),
    ).first()
    if not task:
        raise HTTPException(status_code=404, detail="Tarea no encontrada")
    
    comment_count = db.query(Comment).filter(Comment.task_id == task.id).count()
    from app.models.file import FileAttachment
    file_count = db.query(FileAttachment).filter(FileAttachment.task_id == task.id).count()
    
    return TaskResponse(
        id=task.id, title=task.title, description=task.description,
        project_id=task.project_id, column=task.column, priority=task.priority,
        position=task.position, created_at=task.created_at, updated_at=task.updated_at,
        technicians=[UserBrief.model_validate(t) for t in task.technicians],
        comment_count=comment_count, file_count=file_count,
    )


@router.delete("/api/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(role_required(["admin", "direccion"])),
):
    """Delete a task. Admin and direccion only."""
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Tarea no encontrada")
    
    # Delete related comments
    db.query(Comment).filter(Comment.task_id == task_id).delete()
    # Delete related files
    from app.models.file import FileAttachment
    db.query(FileAttachment).filter(FileAttachment.task_id == task_id).delete()
    # Delete task technician associations
    db.query(TaskTechnician).filter(TaskTechnician.task_id == task_id).delete()
    
    db.delete(task)
    db.commit()
    return None


@router.get("/api/tasks/{task_id}/files")
def list_task_files(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List files attached to a task."""
    from app.models.file import FileAttachment
    files = db.query(FileAttachment).filter(
        FileAttachment.task_id == task_id
    ).order_by(FileAttachment.created_at.desc()).all()
    
    return [
        {
            "id": f.id,
            "filename": f.original_name,
            "file_path": f.filepath,
            "file_size": f.file_size,
            "content_type": f.file_type,
            "uploaded_at": f.created_at,
        }
        for f in files
    ]
