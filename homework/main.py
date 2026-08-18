from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from database import engine, Base, get_db
from models import User, Exam, Result
from schemas import (
    UserResponse,
    ExamCreate,
    ExamResponse,
    ResultResponse
)

from auth import create_token
from dependencies import get_current_user
from middleware import AuthorizationMiddleware
from services import check_result_owner


Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Secure Online Exam API"
)


# =========================
# CORS
# =========================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# =========================
# Authorization Middleware
# =========================

app.add_middleware(
    AuthorizationMiddleware
)


# =========================
# HEALTH
# =========================

@app.get("/health")
def health():
    return {
        "status": "ok"
    }


# =========================
# LOGIN DEMO
# =========================

@app.post("/login")
def login(username: str, role: str):

    if role not in ["admin", "user"]:
        raise HTTPException(
            status_code=400,
            detail="Role không hợp lệ"
        )

    user_id = 1 if role == "admin" else 2

    token = create_token(
        user_id=user_id,
        username=username,
        role=role
    )

    return {
        "access_token": token,
        "token_type": "bearer"
    }


# =========================
# GET EXAMS
# Admin + User
# =========================

@app.get("/exams")
def get_exams(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    exams = db.query(Exam).all()

    return exams


# =========================
# GET MY RESULTS
# User + Admin
# =========================

@app.get("/users/{username}/results")
def get_user_results(
    username: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    # Kiểm tra quyền sở hữu
    check_result_owner(
        current_user,
        username
    )

    user = db.query(User).filter(
        User.username == username
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="Không tìm thấy user"
        )

    results = db.query(Result).filter(
        Result.user_id == user.id
    ).all()

    return results


# =========================
# CREATE EXAM
# Admin
# =========================

@app.post("/admin/exams")
def create_exam(
    exam: ExamCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    new_exam = Exam(
        name=exam.name,
        locked=False
    )

    db.add(new_exam)
    db.commit()
    db.refresh(new_exam)

    return new_exam


# =========================
# LOCK EXAM
# Admin
# =========================

@app.patch("/admin/exams/{exam_id}/lock")
def lock_exam(
    exam_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    exam = db.query(Exam).filter(
        Exam.id == exam_id
    ).first()

    if not exam:
        raise HTTPException(
            status_code=404,
            detail="Không tìm thấy ca thi"
        )

    exam.locked = True

    db.commit()
    db.refresh(exam)

    return {
        "message": "Đã khóa ca thi",
        "exam": exam
    }


# =========================
# DELETE EXAM
# Admin
# =========================

@app.delete("/admin/exams/{exam_id}")
def delete_exam(
    exam_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    exam = db.query(Exam).filter(
        Exam.id == exam_id
    ).first()

    if not exam:
        raise HTTPException(
            status_code=404,
            detail="Không tìm thấy ca thi"
        )

    db.delete(exam)
    db.commit()

    return {
        "message": "Xóa ca thi thành công"
    }


# =========================
# GET ALL RESULTS
# Admin
# =========================

@app.get("/admin/results")
def get_all_results(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    results = db.query(Result).all()

    return results