from sqlalchemy.orm import Session
from app.models.user import User
from app.services.auth_service import hash_password


def seed_database(db: Session):
    """Create initial demo users if they don't exist."""
    
    # Check if admin already exists
    existing_admin = db.query(User).filter(User.email == "admin@kanbanmql.com").first()
    if existing_admin:
        return  # Already seeded
    
    demo_users = [
        {
            "email": "admin@kanbanmql.com",
            "full_name": "Administrador Sistema",
            "password": "admin123",
            "role": "admin",
        },
        {
            "email": "direccion@kanbanmql.com",
            "full_name": "María García López",
            "password": "direccion123",
            "role": "direccion",
        },
        {
            "email": "tecnico@kanbanmql.com",
            "full_name": "Carlos Rodríguez Martín",
            "password": "tecnico123",
            "role": "tecnico",
        },
        {
            "email": "tecnico2@kanbanmql.com",
            "full_name": "Ana Fernández Ruiz",
            "password": "tecnico123",
            "role": "tecnico",
        },
        {
            "email": "cliente@kanbanmql.com",
            "full_name": "Industrias Martínez S.L.",
            "password": "cliente123",
            "role": "cliente",
        },
        {
            "email": "operario@kanbanmql.com",
            "full_name": "Pedro Sánchez Gómez",
            "password": "operario123",
            "role": "operario",
        },
        {
            "email": "operario2@kanbanmql.com",
            "full_name": "Laura Díaz Torres",
            "password": "operario123",
            "role": "operario",
        },
    ]
    
    for user_data in demo_users:
        user = User(
            email=user_data["email"],
            full_name=user_data["full_name"],
            hashed_password=hash_password(user_data["password"]),
            role=user_data["role"],
        )
        db.add(user)
    
    db.commit()
    print("✅ Base de datos inicializada con usuarios demo")
    print("   Credenciales:")
    for u in demo_users:
        print(f"   - {u['role']:12s} → {u['email']} / {u['password']}")
