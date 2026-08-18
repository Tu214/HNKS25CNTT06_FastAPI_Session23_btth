from pydantic import BaseModel


class UserResponse(BaseModel):
    id: int
    username: str
    role: str


class ExamCreate(BaseModel):
    name: str


class ExamResponse(BaseModel):
    id: int
    name: str
    locked: bool


class ResultResponse(BaseModel):
    id: int
    user_id: int
    exam_id: int
    score: int