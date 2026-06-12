import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.database import engine, Base, SessionLocal
from app.config import get_settings
from app.seed import seed_database

# Import all models to register them with Base
import app.models  # noqa: F401

settings = get_settings()

app = FastAPI(
    title="KanbanMQL API",
    description="Sistema de gestión de instalación de maquinaria con Kanban",
    version="1.0.0",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:4301",
        "http://127.0.0.1:4301",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
from app.routers import auth, users, projects, tasks, machines, courses, exams, maintenance, uploads

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(projects.router)
app.include_router(tasks.router)
app.include_router(machines.router)
app.include_router(courses.router)
app.include_router(exams.router)
app.include_router(maintenance.router)
app.include_router(uploads.router)

# Serve uploaded files
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")


@app.on_event("startup")
def startup_event():
    """Create tables and seed initial data on startup."""
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()


@app.get("/api/health")
def health_check():
    return {"status": "ok", "app": "KanbanMQL"}
