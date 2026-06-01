from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.middleware.auth import get_current_user
from app.models.article import Article
from app.models.user import User
from app.schemas.quiz import QuizQuestion
from app.services.claude_service import (
    explain_word_in_context,
    generate_example_sentence,
    generate_quiz_questions,
)

router = APIRouter()


# ─────────────────────────────────────────────
# ExplainRequest / ExampleRequest
# ─────────────────────────────────────────────
# Nó là gì?
#   Pydantic models nhỏ định nghĩa cấu trúc request body ngay trong router.
#   Thường schemas để trong schemas/ folder, nhưng 2 cái này chỉ dùng ở đây
#   nên để luôn trong file cho gọn.
#
# Tại sao có nó?
#   FastAPI cần biết body của POST request có format gì để parse và validate.
#   Không có class này → không biết request body cần field nào.
#
# Có thể bỏ không?
#   Có thể chuyển vào schemas/claude.py nếu muốn tổ chức chuẩn hơn.
# ─────────────────────────────────────────────
class ExplainRequest(BaseModel):
    word: str       # từ cần giải thích
    sentence: str   # câu chứa từ đó (ngữ cảnh)


class ExampleRequest(BaseModel):
    word: str
    category: str = "general"  # ngữ cảnh tech: backend, frontend, devops...


# ─────────────────────────────────────────────
# generate_article_quiz
# ─────────────────────────────────────────────
# Nó là gì?
#   Endpoint POST /api/claude/article/{article_id}/quiz
#   Lấy nội dung bài đọc từ DB → gửi đến Claude → nhận câu hỏi trắc nghiệm.
#   num_questions là query param: /quiz?num_questions=3 (mặc định 5).
#
# Tại sao có nó?
#   Tạo câu hỏi comprehension tự động sau khi đọc bài — tính năng AI nổi bật nhất.
#   User click "Generate Quiz with AI" → gọi endpoint này → hiện quiz ngay.
#
# Lưu ý về performance:
#   Gọi Claude API mất 2-5 giây → endpoint này "chậm" hơn các endpoint khác.
#   Frontend nên hiện loading state (spinner) trong lúc chờ.
#
# Có thể bỏ không?
#   Được — app vẫn hoạt động, chỉ mất tính năng AI quiz từ bài đọc.
# ─────────────────────────────────────────────
@router.post("/article/{article_id}/quiz", response_model=list[QuizQuestion])
async def generate_article_quiz(
    article_id: int,
    num_questions: int = 5,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    article = await db.get(Article, article_id)
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")

    questions = generate_quiz_questions(article.content, num_questions)
    return questions


# ─────────────────────────────────────────────
# explain_word
# ─────────────────────────────────────────────
# Nó là gì?
#   Endpoint POST /api/claude/explain
#   Gửi từ + câu ví dụ → Claude giải thích nghĩa từ trong ngữ cảnh đó.
#
# Tại sao có nó?
#   Từ điển cho nghĩa chung, Claude cho nghĩa trong ngữ cảnh tech cụ thể.
#   VD: "deploy" trong câu "We deploy to AWS every Friday" khác với nghĩa chung.
#
# Có thể bỏ không?
#   Được — tính năng phụ trợ, không ảnh hưởng core flow.
# ─────────────────────────────────────────────
@router.post("/explain", response_model=str)
async def explain_word(
    body: ExplainRequest,
    _: User = Depends(get_current_user),
):
    return explain_word_in_context(body.word, body.sentence)


# ─────────────────────────────────────────────
# get_example_sentence
# ─────────────────────────────────────────────
# Nó là gì?
#   Endpoint POST /api/claude/example
#   Yêu cầu Claude tạo câu ví dụ tự nhiên cho từ vựng trong ngữ cảnh tech.
#
# Tại sao có nó?
#   Khi thêm từ mới, user có thể để example_sentence trống và dùng AI điền vào.
#   Câu ví dụ hay giúp nhớ từ tốt hơn là chỉ đọc definition.
#
# Có thể bỏ không?
#   Được — user có thể tự nhập example sentence khi add word.
# ─────────────────────────────────────────────
@router.post("/example", response_model=str)
async def get_example_sentence(
    body: ExampleRequest,
    _: User = Depends(get_current_user),
):
    return generate_example_sentence(body.word, body.category)
