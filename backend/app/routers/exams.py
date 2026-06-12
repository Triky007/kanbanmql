import json
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload
from typing import List
from app.database import get_db
from app.models.user import User
from app.models.exam import Exam, ExamQuestion, ExamAttempt
from app.schemas.exam import (
    ExamCreate, ExamUpdate, ExamResponse, ExamDetailResponse,
    ExamQuestionCreate, ExamQuestionResponse, ExamQuestionFullResponse,
    ExamSubmission, ExamAttemptResponse,
)
from app.schemas.user import UserBrief
from app.services.auth_service import get_current_user
from app.services.rbac import role_required

router = APIRouter(prefix="/api/exams", tags=["Exámenes"])


@router.get("", response_model=List[ExamResponse])
def list_exams(
    course_id: int = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all exams."""
    query = db.query(Exam)
    if course_id:
        query = query.filter(Exam.course_id == course_id)
    
    exams = query.order_by(Exam.created_at.desc()).all()
    
    result = []
    for exam in exams:
        question_count = db.query(ExamQuestion).filter(ExamQuestion.exam_id == exam.id).count()
        result.append(ExamResponse(
            id=exam.id, title=exam.title, passing_score=exam.passing_score,
            course_id=exam.course_id, created_at=exam.created_at,
            question_count=question_count,
        ))
    return result


@router.post("", response_model=ExamResponse, status_code=status.HTTP_201_CREATED)
def create_exam(
    exam_data: ExamCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(role_required(["admin", "direccion", "tecnico"])),
):
    """Create an exam for a course."""
    exam = Exam(
        course_id=exam_data.course_id,
        title=exam_data.title,
        passing_score=exam_data.passing_score,
    )
    db.add(exam)
    db.commit()
    db.refresh(exam)
    return ExamResponse(
        id=exam.id, title=exam.title, passing_score=exam.passing_score,
        course_id=exam.course_id, created_at=exam.created_at, question_count=0,
    )


@router.get("/{exam_id}", response_model=ExamDetailResponse)
def get_exam(
    exam_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get exam with questions (without correct answers for operarios)."""
    exam = db.query(Exam).filter(Exam.id == exam_id).first()
    if not exam:
        raise HTTPException(status_code=404, detail="Examen no encontrado")
    
    questions = db.query(ExamQuestion).filter(
        ExamQuestion.exam_id == exam_id
    ).order_by(ExamQuestion.position).all()
    
    return ExamDetailResponse(
        id=exam.id, title=exam.title, passing_score=exam.passing_score,
        course_id=exam.course_id, created_at=exam.created_at,
        questions=[ExamQuestionResponse(
            id=q.id, question_text=q.question_text,
            option_a=q.option_a, option_b=q.option_b,
            option_c=q.option_c, option_d=q.option_d,
            position=q.position,
        ) for q in questions],
    )


@router.get("/{exam_id}/full", response_model=List[ExamQuestionFullResponse])
def get_exam_questions_full(
    exam_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(role_required(["admin", "direccion", "tecnico"])),
):
    """Get exam questions with correct answers. Admin/direccion/tecnico only."""
    questions = db.query(ExamQuestion).filter(
        ExamQuestion.exam_id == exam_id
    ).order_by(ExamQuestion.position).all()
    return questions


@router.post("/{exam_id}/questions", response_model=ExamQuestionFullResponse, status_code=status.HTTP_201_CREATED)
def add_question(
    exam_id: int,
    question_data: ExamQuestionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(role_required(["admin", "direccion", "tecnico"])),
):
    """Add a question to an exam."""
    exam = db.query(Exam).filter(Exam.id == exam_id).first()
    if not exam:
        raise HTTPException(status_code=404, detail="Examen no encontrado")
    
    if question_data.correct_option not in ["a", "b", "c", "d"]:
        raise HTTPException(status_code=400, detail="Opción correcta debe ser a, b, c o d")
    
    question = ExamQuestion(
        exam_id=exam_id,
        question_text=question_data.question_text,
        option_a=question_data.option_a,
        option_b=question_data.option_b,
        option_c=question_data.option_c,
        option_d=question_data.option_d,
        correct_option=question_data.correct_option,
        position=question_data.position,
    )
    db.add(question)
    db.commit()
    db.refresh(question)
    return question


@router.post("/{exam_id}/submit", response_model=ExamAttemptResponse)
def submit_exam(
    exam_id: int,
    submission: ExamSubmission,
    db: Session = Depends(get_db),
    current_user: User = Depends(role_required(["operario"])),
):
    """Submit exam answers. Operario only."""
    exam = db.query(Exam).filter(Exam.id == exam_id).first()
    if not exam:
        raise HTTPException(status_code=404, detail="Examen no encontrado")
    
    questions = db.query(ExamQuestion).filter(ExamQuestion.exam_id == exam_id).all()
    if not questions:
        raise HTTPException(status_code=400, detail="El examen no tiene preguntas")
    
    # Calculate score
    correct = 0
    total = len(questions)
    for question in questions:
        answer = submission.answers.get(str(question.id), "")
        if answer.lower() == question.correct_option.lower():
            correct += 1
    
    score = int((correct / total) * 100)
    passed = score >= exam.passing_score
    
    attempt = ExamAttempt(
        exam_id=exam_id,
        user_id=current_user.id,
        score=score,
        passed=passed,
        answers=json.dumps(submission.answers),
    )
    db.add(attempt)
    db.commit()
    db.refresh(attempt)
    
    return ExamAttemptResponse(
        id=attempt.id, exam_id=attempt.exam_id,
        user_id=attempt.user_id, score=attempt.score,
        passed=attempt.passed, completed_at=attempt.completed_at,
        user=UserBrief.model_validate(current_user),
    )


@router.get("/{exam_id}/results", response_model=List[ExamAttemptResponse])
def get_exam_results(
    exam_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get exam results. Operarios see only their own. Others see all."""
    query = db.query(ExamAttempt).filter(ExamAttempt.exam_id == exam_id).options(
        joinedload(ExamAttempt.user)
    )
    
    if current_user.role == "operario":
        query = query.filter(ExamAttempt.user_id == current_user.id)
    elif current_user.role == "cliente":
        raise HTTPException(status_code=403, detail="No tienes acceso a los resultados")
    
    attempts = query.order_by(ExamAttempt.completed_at.desc()).all()
    return attempts
