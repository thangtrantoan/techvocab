from pydantic import BaseModel


class QuizQuestion(BaseModel):
    question: str
    options: list[str]       # 4 multiple-choice options
    correct_index: int        # index of correct option
    explanation: str = ""


class QuizSubmit(BaseModel):
    word_id: int
    quality: int              # SM-2 quality score 0-5


class QuizResult(BaseModel):
    word_id: int
    next_review_days: int
    easiness_factor: float
    message: str
