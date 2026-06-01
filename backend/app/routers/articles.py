from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.middleware.auth import get_current_user
from app.models.article import Article
from app.models.user import User
from app.schemas.article import ArticleCreate, ArticleOut

router = APIRouter()


# ─────────────────────────────────────────────
# list_articles
# ─────────────────────────────────────────────
# Nó là gì?
#   Endpoint GET /api/articles — lấy danh sách bài đọc, mới nhất trước.
#   order_by(Article.created_at.desc()) → sắp xếp giảm dần theo ngày tạo.
#
# Tại sao có nó?
#   Trang Articles cần hiển thị danh sách bài đọc để user chọn đọc.
#   Sắp xếp mới nhất trước vì user thường muốn đọc bài mới.
#
# Có thể bỏ không?
#   Không — tính năng cốt lõi của trang đọc bài.
# ─────────────────────────────────────────────
@router.get("/", response_model=list[ArticleOut])
async def list_articles(
    category: str | None = None,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    query = select(Article).order_by(Article.created_at.desc())
    if category:
        query = query.where(Article.category == category)
    result = await db.scalars(query)
    return result.all()


# ─────────────────────────────────────────────
# create_article
# ─────────────────────────────────────────────
# Nó là gì?
#   Endpoint POST /api/articles — thêm bài đọc mới vào hệ thống.
#   User tự paste bài báo tiếng Anh vào đây để lưu và tạo quiz sau.
#
# Tại sao có nó?
#   Bài đọc cần được lưu vào DB để:
#   1. Hiển thị lại cho user đọc
#   2. Claude generate quiz dựa trên nội dung bài
#
# Có thể bỏ không?
#   Không — không có endpoint này thì không thêm được bài đọc mới.
# ─────────────────────────────────────────────
@router.post("/", response_model=ArticleOut, status_code=201)
async def create_article(
    body: ArticleCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    article = Article(**body.model_dump())
    db.add(article)
    await db.commit()
    await db.refresh(article)
    return article


# ─────────────────────────────────────────────
# get_article
# ─────────────────────────────────────────────
# Nó là gì?
#   Endpoint GET /api/articles/{article_id} — lấy nội dung đầy đủ 1 bài đọc.
#   Dùng khi user click vào 1 bài trong list → frontend load nội dung đầy đủ.
#
# Tại sao có nó?
#   list_articles chỉ trả đủ để hiển thị danh sách (title, category...).
#   Khi đọc bài cần nội dung đầy đủ → gọi riêng endpoint này để tránh
#   load content của TẤT CẢ bài mỗi lần vào trang danh sách (tốn bandwidth).
#
# Có thể bỏ không?
#   Nếu list_articles đã trả về content đầy đủ thì có thể bỏ,
#   nhưng sẽ chậm và tốn data hơn khi có nhiều bài.
# ─────────────────────────────────────────────
@router.get("/{article_id}", response_model=ArticleOut)
async def get_article(
    article_id: int,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    article = await db.get(Article, article_id)
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    return article
