from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate, UserResponse, UserBrief
from app.services.auth_service import hash_password
from app.services.rbac import role_required, VALID_ROLES

router = APIRouter(prefix="/api/users", tags=["Usuarios"])


@router.get("", response_model=List[UserResponse])
def list_users(
    role: Optional[str] = None,
    is_active: Optional[bool] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(role_required(["admin"])),
):
    """List all users. Admin only."""
    query = db.query(User)
    if role:
        query = query.filter(User.role == role)
    if is_active is not None:
        query = query.filter(User.is_active == is_active)
    return query.order_by(User.created_at.desc()).all()


@router.get("/by-role/{role}", response_model=List[UserBrief])
def list_users_by_role(
    role: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(role_required(["admin", "direccion"])),
):
    """List users by role. Admin and direccion."""
    if role not in VALID_ROLES:
        raise HTTPException(status_code=400, detail=f"Rol inválido: {role}")
    users = db.query(User).filter(User.role == role, User.is_active == True).all()
    return users


@router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(
    user_data: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(role_required(["admin"])),
):
    """Create a new user. Admin only."""
    # Validate role
    if user_data.role not in VALID_ROLES:
        raise HTTPException(status_code=400, detail=f"Rol inválido: {user_data.role}")
    
    # Check email uniqueness
    existing = db.query(User).filter(User.email == user_data.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="El email ya está registrado")
    
    user = User(
        email=user_data.email,
        full_name=user_data.full_name,
        hashed_password=hash_password(user_data.password),
        role=user_data.role,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.put("/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int,
    user_data: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(role_required(["admin"])),
):
    """Update a user. Admin only."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    if user_data.email is not None:
        existing = db.query(User).filter(User.email == user_data.email, User.id != user_id).first()
        if existing:
            raise HTTPException(status_code=400, detail="El email ya está registrado")
        user.email = user_data.email
    
    if user_data.full_name is not None:
        user.full_name = user_data.full_name
    if user_data.role is not None:
        if user_data.role not in VALID_ROLES:
            raise HTTPException(status_code=400, detail=f"Rol inválido: {user_data.role}")
        user.role = user_data.role
    if user_data.password is not None:
        user.hashed_password = hash_password(user_data.password)
    if user_data.is_active is not None:
        user.is_active = user_data.is_active
    
    db.commit()
    db.refresh(user)
    return user


@router.delete("/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(role_required(["admin"])),
):
    """Deactivate a user (soft delete). Admin only."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    if user.id == current_user.id:
        raise HTTPException(status_code=400, detail="No puedes desactivarte a ti mismo")
    
    user.is_active = False
    db.commit()
    return {"message": "Usuario desactivado"}
