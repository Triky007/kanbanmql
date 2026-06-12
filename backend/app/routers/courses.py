from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models.user import User
from app.models.course import Course, CourseContent
from app.schemas.course import (
    CourseCreate, CourseUpdate, CourseResponse,
    CourseContentCreate, CourseContentUpdate, CourseContentResponse,
)
from app.services.auth_service import get_current_user
from app.services.rbac import role_required

router = APIRouter(prefix="/api/courses", tags=["Formaciones"])


@router.get("", response_model=List[CourseResponse])
def list_courses(
    machine_id: int = None,
    machine_part_id: int = None,
    course_type: str = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all courses with optional filters."""
    query = db.query(Course)
    if machine_id:
        query = query.filter(Course.machine_id == machine_id)
    if machine_part_id:
        query = query.filter(Course.machine_part_id == machine_part_id)
    if course_type:
        query = query.filter(Course.course_type == course_type)
    
    courses = query.order_by(Course.created_at.desc()).all()
    
    result = []
    for course in courses:
        from app.models.exam import Exam
        exam_count = db.query(Exam).filter(Exam.course_id == course.id).count()
        
        contents = []
        for content in sorted(course.contents, key=lambda c: c.position):
            from app.models.file import FileAttachment
            file_count = db.query(FileAttachment).filter(
                FileAttachment.course_content_id == content.id
            ).count()
            contents.append(CourseContentResponse(
                id=content.id, course_id=content.course_id,
                title=content.title, content_text=content.content_text,
                position=content.position, created_at=content.created_at,
                file_count=file_count,
            ))
        
        result.append(CourseResponse(
            id=course.id, title=course.title, description=course.description,
            course_type=course.course_type, machine_id=course.machine_id,
            machine_part_id=course.machine_part_id, created_at=course.created_at,
            contents=contents, exam_count=exam_count,
        ))
    
    return result


@router.post("", response_model=CourseResponse, status_code=status.HTTP_201_CREATED)
def create_course(
    course_data: CourseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(role_required(["admin", "direccion", "tecnico"])),
):
    """Create a course. Admin, direccion and tecnico."""
    course = Course(**course_data.model_dump())
    db.add(course)
    db.commit()
    db.refresh(course)
    return CourseResponse(
        id=course.id, title=course.title, description=course.description,
        course_type=course.course_type, machine_id=course.machine_id,
        machine_part_id=course.machine_part_id, created_at=course.created_at,
        contents=[], exam_count=0,
    )


@router.get("/{course_id}", response_model=CourseResponse)
def get_course(
    course_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get course details with content."""
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Curso no encontrado")
    
    from app.models.exam import Exam
    exam_count = db.query(Exam).filter(Exam.course_id == course.id).count()
    
    contents = []
    for content in sorted(course.contents, key=lambda c: c.position):
        from app.models.file import FileAttachment
        file_count = db.query(FileAttachment).filter(
            FileAttachment.course_content_id == content.id
        ).count()
        contents.append(CourseContentResponse(
            id=content.id, course_id=content.course_id,
            title=content.title, content_text=content.content_text,
            position=content.position, created_at=content.created_at,
            file_count=file_count,
        ))
    
    return CourseResponse(
        id=course.id, title=course.title, description=course.description,
        course_type=course.course_type, machine_id=course.machine_id,
        machine_part_id=course.machine_part_id, created_at=course.created_at,
        contents=contents, exam_count=exam_count,
    )


@router.put("/{course_id}", response_model=CourseResponse)
def update_course(
    course_id: int,
    course_data: CourseUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(role_required(["admin", "direccion", "tecnico"])),
):
    """Update a course."""
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Curso no encontrado")
    
    update_data = course_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(course, key, value)
    
    db.commit()
    db.refresh(course)
    return get_course(course_id, db, current_user)


@router.post("/{course_id}/content", response_model=CourseContentResponse, status_code=status.HTTP_201_CREATED)
def create_course_content(
    course_id: int,
    content_data: CourseContentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(role_required(["admin", "direccion", "tecnico"])),
):
    """Add content to a course."""
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Curso no encontrado")
    
    content = CourseContent(
        course_id=course_id,
        title=content_data.title,
        content_text=content_data.content_text,
        position=content_data.position,
    )
    db.add(content)
    db.commit()
    db.refresh(content)
    return CourseContentResponse(
        id=content.id, course_id=content.course_id,
        title=content.title, content_text=content.content_text,
        position=content.position, created_at=content.created_at,
        file_count=0,
    )


@router.put("/content/{content_id}", response_model=CourseContentResponse)
def update_course_content(
    content_id: int,
    content_data: CourseContentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(role_required(["admin", "direccion", "tecnico"])),
):
    """Update course content."""
    content = db.query(CourseContent).filter(CourseContent.id == content_id).first()
    if not content:
        raise HTTPException(status_code=404, detail="Contenido no encontrado")
    
    update_data = content_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(content, key, value)
    
    db.commit()
    db.refresh(content)
    return CourseContentResponse(
        id=content.id, course_id=content.course_id,
        title=content.title, content_text=content.content_text,
        position=content.position, created_at=content.created_at,
        file_count=0,
    )
