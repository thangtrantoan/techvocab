from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.middleware.auth import get_current_user
from app.models.progress import UserWordProgress
from app.models.user import User
from app.models.word import Word
from app.schemas.quiz import QuizResult, QuizSubmit
from app.schemas.word import WordOut
from app.services.spaced_repetition import calculate_sm2

router = APIRouter()


# ─────────────────────────────────────────────
# get_due_words
# ─────────────────────────────────────────────
# Nó là gì?
#   Endpoint GET /api/quiz/due — trả về danh sách từ cần ôn hôm nay.
#   Gồm 2 nhóm:
#   1. Từ đã học trước đây và đến hạn ôn lại (next_review_at <= now)
#   2. Từ hoàn toàn mới, chưa bao giờ học (không có record trong progress)
#
# Tại sao có nó?
#   Đây là "danh sách bài tập hôm nay" của user — cốt lõi của spaced repetition.
#   Frontend gọi endpoint này mỗi khi user vào trang Quiz.
#
# Lưu ý về query:
#   Dùng set operations: due_word_ids | new_word_ids
#   | là union của 2 set Python — gộp không trùng lặp.
#   .notin_(seen_ids) → SQL: WHERE id NOT IN (1, 2, 3...)
#
# Có thể bỏ không?
#   Không — đây là tim của tính năng spaced repetition.
# ─────────────────────────────────────────────
@router.get("/due", response_model=list[WordOut])
async def get_due_words(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    now = datetime.now(UTC)

    # Nhóm 1: từ đã học, đến lịch ôn lại
    progress_rows = await db.scalars(
        select(UserWordProgress)
        .where(UserWordProgress.user_id == current_user.id)
        .where(UserWordProgress.next_review_at <= now)
    )
    due_word_ids = {p.word_id for p in progress_rows.all()}

    # Lấy tất cả từ đã từng học (kể cả chưa đến hạn) để tìm từ mới
    all_progress = await db.scalars(
        select(UserWordProgress).where(UserWordProgress.user_id == current_user.id)
    )
    seen_ids = {p.word_id for p in all_progress.all()}

    # Nhóm 2: từ hoàn toàn mới, tối đa 10 từ/ngày để không quá tải
    new_words = await db.scalars(
        select(Word).where(Word.id.notin_(seen_ids)).limit(10)
    )
    new_word_ids = {w.id for w in new_words.all()}

    combined_ids = due_word_ids | new_word_ids
    if not combined_ids:
        return []

    words = await db.scalars(select(Word).where(Word.id.in_(combined_ids)))
    return words.all()


# ─────────────────────────────────────────────
# submit_quiz_answer
# ─────────────────────────────────────────────
# Nó là gì?
#   Endpoint POST /api/quiz/submit — user nộp kết quả sau khi ôn 1 từ.
#   Nhận word_id + quality (0-5) → chạy SM-2 → cập nhật progress trong DB.
#
# Tại sao có nó?
#   Sau khi user flip card và tự đánh giá mức độ nhớ → app cần ghi lại
#   để tính lần ôn tiếp theo. Không có endpoint này → app không học được
#   gì từ hành vi của user.
#
# Logic quan trọng:
#   Lần đầu ôn từ → chưa có progress record → tạo mới.
#   Lần sau → tìm record cũ → update với kết quả SM-2 mới.
#   Đây là pattern INSERT OR UPDATE (upsert).
#
# Có thể bỏ không?
#   Không — không có endpoint này thì SM-2 không hoạt động.
#   App sẽ hỏi cùng 1 từ mãi không biết user đã nhớ hay chưa.
# ─────────────────────────────────────────────
@router.post("/submit", response_model=QuizResult)
async def submit_quiz_answer(
    body: QuizSubmit,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not 0 <= body.quality <= 5:
        raise HTTPException(status_code=400, detail="quality must be 0-5")

    word = await db.get(Word, body.word_id)
    if not word:
        raise HTTPException(status_code=404, detail="Word not found")

    # Tìm progress record hiện tại của user với từ này
    progress = await db.scalar(
        select(UserWordProgress)
        .where(UserWordProgress.user_id == current_user.id)
        .where(UserWordProgress.word_id == body.word_id)
    )

    if not progress:
        # Lần đầu ôn từ này → tạo record mới với giá trị mặc định
        progress = UserWordProgress(user_id=current_user.id, word_id=body.word_id)
        db.add(progress)

    # Tính toán SM-2 dựa trên state hiện tại + quality user vừa chọn
    result = calculate_sm2(
        quality=body.quality,
        repetitions=progress.repetitions,
        easiness_factor=progress.easiness_factor,
        interval_days=progress.interval_days,
    )

    # Ghi kết quả mới vào DB
    progress.repetitions = result.repetitions
    progress.easiness_factor = result.easiness_factor
    progress.interval_days = result.interval_days
    progress.next_review_at = result.next_review_at
    progress.last_reviewed_at = datetime.now(UTC)

    await db.commit()

    message = "Great job! Keep it up." if body.quality >= 4 else "Review again soon to reinforce this word."
    return QuizResult(
        word_id=body.word_id,
        next_review_days=result.interval_days,
        easiness_factor=result.easiness_factor,
        message=message,
    )
