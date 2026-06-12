from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.models.project import Project, project_technicians
from app.services.auth_service import get_current_user


# Valid roles in the system
VALID_ROLES = ["admin", "direccion", "tecnico", "cliente", "operario"]

# Role hierarchy for permission inheritance
# admin inherits all permissions from direccion
ROLE_HIERARCHY = {
    "admin": ["admin", "direccion", "tecnico"],
    "direccion": ["direccion"],
    "tecnico": ["tecnico"],
    "cliente": ["cliente"],
    "operario": ["operario"],
}


def role_required(allowed_roles: list[str]):
    """
    Dependency factory: restricts endpoint access to specific roles.
    Admin always has access if 'direccion' is in allowed_roles.
    
    Usage:
        @router.get("/admin-only")
        def admin_endpoint(user: User = Depends(role_required(["admin"]))):
            ...
    """
    def role_checker(current_user: User = Depends(get_current_user)) -> User:
        # Admin inherits direccion permissions
        effective_roles = set(allowed_roles)
        if "direccion" in effective_roles:
            effective_roles.add("admin")
        if "tecnico" in effective_roles:
            effective_roles.add("admin")
            effective_roles.add("direccion")
        
        if current_user.role not in effective_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="No tienes permisos para realizar esta acción",
            )
        return current_user
    return role_checker


def get_project_with_access(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Project:
    """
    Dependency: get a project and verify the user has access to it.
    - admin/direccion: access to all projects
    - tecnico: access to assigned projects
    - cliente: access to owned projects
    - operario: access to assigned projects (via project technicians — if linked)
    """
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Proyecto no encontrado",
        )
    
    # Admin and direccion see everything
    if current_user.role in ["admin", "direccion"]:
        return project
    
    # Cliente sees only their own projects
    if current_user.role == "cliente":
        if project.client_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="No tienes acceso a este proyecto",
            )
        return project
    
    # Tecnico and operario see assigned projects
    if current_user.role in ["tecnico", "operario"]:
        is_assigned = db.query(project_technicians).filter(
            project_technicians.c.project_id == project_id,
            project_technicians.c.user_id == current_user.id,
        ).first()
        if not is_assigned:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="No estás asignado a este proyecto",
            )
        return project
    
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="No tienes acceso a este proyecto",
    )
