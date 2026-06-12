import os
import uuid
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import Optional, List
from app.database import get_db
from app.models.user import User
from app.models.file import FileAttachment
from app.schemas.file import FileResponse as FileResponseSchema
from app.config import get_settings
from app.services.auth_service import get_current_user
from app.services.rbac import role_required

settings = get_settings()
router = APIRouter(prefix="/api/files", tags=["Archivos"])


@router.post("/upload", response_model=FileResponseSchema, status_code=201)
async def upload_file(
    file: UploadFile = File(...),
    task_id: Optional[int] = Form(None),
    machine_id: Optional[int] = Form(None),
    machine_part_id: Optional[int] = Form(None),
    course_content_id: Optional[int] = Form(None),
    maintenance_id: Optional[int] = Form(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(role_required(["admin", "direccion", "tecnico"])),
):
    """Upload a file and attach it to an entity."""
    # Create uploads directory if it doesn't exist
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    
    # Determine file type from extension
    ext = os.path.splitext(file.filename)[1].lower()
    if ext in [".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg"]:
        file_type = "image"
    elif ext in [".pdf"]:
        file_type = "document"
    else:
        file_type = "document"
    
    # Generate unique filename
    unique_name = f"{uuid.uuid4().hex}{ext}"
    filepath = os.path.join(settings.UPLOAD_DIR, unique_name)
    
    # Save file
    contents = await file.read()
    with open(filepath, "wb") as f:
        f.write(contents)
    
    # Create database record
    attachment = FileAttachment(
        filename=unique_name,
        filepath=filepath,
        original_name=file.filename,
        file_type=file_type,
        file_size=len(contents),
        uploaded_by=current_user.id,
        task_id=task_id,
        machine_id=machine_id,
        machine_part_id=machine_part_id,
        course_content_id=course_content_id,
        maintenance_id=maintenance_id,
    )
    db.add(attachment)
    db.commit()
    db.refresh(attachment)
    return attachment


@router.get("/{file_id}")
def get_file(
    file_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Download a file."""
    attachment = db.query(FileAttachment).filter(FileAttachment.id == file_id).first()
    if not attachment:
        raise HTTPException(status_code=404, detail="Archivo no encontrado")
    
    if not os.path.exists(attachment.filepath):
        raise HTTPException(status_code=404, detail="Archivo no encontrado en disco")
    
    return FileResponse(
        attachment.filepath,
        filename=attachment.original_name,
        media_type="application/octet-stream",
    )


@router.get("/by-entity/", response_model=List[FileResponseSchema])
def list_files_by_entity(
    task_id: Optional[int] = None,
    machine_id: Optional[int] = None,
    machine_part_id: Optional[int] = None,
    course_content_id: Optional[int] = None,
    maintenance_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List files attached to a specific entity."""
    query = db.query(FileAttachment)
    if task_id:
        query = query.filter(FileAttachment.task_id == task_id)
    if machine_id:
        query = query.filter(FileAttachment.machine_id == machine_id)
    if machine_part_id:
        query = query.filter(FileAttachment.machine_part_id == machine_part_id)
    if course_content_id:
        query = query.filter(FileAttachment.course_content_id == course_content_id)
    if maintenance_id:
        query = query.filter(FileAttachment.maintenance_id == maintenance_id)
    
    return query.order_by(FileAttachment.created_at.desc()).all()


@router.delete("/{file_id}")
def delete_file(
    file_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(role_required(["admin"])),
):
    """Delete a file. Admin only."""
    attachment = db.query(FileAttachment).filter(FileAttachment.id == file_id).first()
    if not attachment:
        raise HTTPException(status_code=404, detail="Archivo no encontrado")
    
    # Delete from disk
    if os.path.exists(attachment.filepath):
        os.remove(attachment.filepath)
    
    # Delete from database
    db.delete(attachment)
    db.commit()
    return {"message": "Archivo eliminado"}
