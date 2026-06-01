from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.middleware.auth import get_current_user
from app.models.user import User
from app.models.word import Word
from app.schemas.word import WordCreate, WordOut

router = APIRouter()


# ─────────────────────────────────────────────
# list_words
# ─────────────────────────────────────────────
# Nó là gì?
#   Endpoint GET /api/words — lấy toàn bộ danh sách từ vựng.
#   Hỗ trợ lọc theo category qua query param: GET /api/words?category=backend
#
# Tại sao có nó?
#   Trang vocab list cần load danh sách từ. Frontend gọi endpoint này khi vào trang.
#
# Lưu ý:
#   _: User = Depends(get_current_user) → dùng _ vì không cần dùng user object,
#   chỉ cần đảm bảo đã đăng nhập (nếu không có token → 401 tự động).
#
# Có thể bỏ không?
#   Không — đây là tính năng cốt lõi.
# ─────────────────────────────────────────────
@router.get("/", response_model=list[WordOut])
async def list_words(
    category: str | None = None,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    query = select(Word)
    if category:
        query = query.where(Word.category == category)
    result = await db.scalars(query)
    return result.all()


# ─────────────────────────────────────────────
# create_word
# ─────────────────────────────────────────────
# Nó là gì?
#   Endpoint POST /api/words — thêm từ mới vào database.
#   body.model_dump() → chuyển Pydantic object thành dict → **dict unpacks vào Word().
#
# Tại sao có nó?
#   User nhập từ mới trên giao diện → frontend gọi endpoint này → lưu vào DB.
#
# Lưu ý:
#   await db.refresh(word) sau commit → lấy lại object từ DB bao gồm id tự sinh.
#   Không refresh → trả về word chưa có id.
#
# Có thể bỏ không?
#   Không — không có endpoint này thì không thêm được từ vào app.
# ─────────────────────────────────────────────
@router.post("/", response_model=WordOut, status_code=201)
async def create_word(
    body: WordCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    word = Word(**body.model_dump())
    db.add(word)
    await db.commit()
    await db.refresh(word)
    return word


# ─────────────────────────────────────────────
# get_word
# ─────────────────────────────────────────────
# Nó là gì?
#   Endpoint GET /api/words/{word_id} — lấy chi tiết 1 từ theo id.
#   db.get(Word, word_id) → query nhanh nhất theo primary key, không cần select().
#
# Tại sao có nó?
#   Khi cần xem chi tiết 1 từ (definition, example...) thay vì load cả list.
#
# Có thể bỏ không?
#   Trong app này có thể bỏ vì đã load cả list. Nhưng khi app lớn hơn
#   (có trang detail riêng) thì cần thiết.
# ─────────────────────────────────────────────
@router.get("/{word_id}", response_model=WordOut)
async def get_word(
    word_id: int,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    word = await db.get(Word, word_id)
    if not word:
        raise HTTPException(status_code=404, detail="Word not found")
    return word


# ─────────────────────────────────────────────
# delete_word
# ─────────────────────────────────────────────
# Nó là gì?
#   Endpoint DELETE /api/words/{word_id} — xoá từ khỏi database.
#   status_code=204 (No Content) vì không có gì để trả về sau khi xoá.
#
# Tại sao có nó?
#   User muốn xoá từ đã học xong hoặc thêm nhầm.
#
# Lưu ý:
#   Xoá word sẽ kéo theo xoá UserWordProgress liên quan nếu có
#   cascade delete được setup trong model (hiện tại chưa có → cần chú ý).
#
# Có thể bỏ không?
#   Được — app vẫn chạy. Nhưng user sẽ không xoá được từ.
# ─────────────────────────────────────────────
@router.delete("/{word_id}", status_code=204)
async def delete_word(
    word_id: int,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    word = await db.get(Word, word_id)
    if not word:
        raise HTTPException(status_code=404, detail="Word not found")
    await db.delete(word)
    await db.commit()
