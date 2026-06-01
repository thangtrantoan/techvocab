from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.user import User
from app.schemas.user import Token, UserLogin, UserOut, UserRegister
from app.services.auth_service import create_access_token, hash_password, verify_password

router = APIRouter()


# ─────────────────────────────────────────────
# register
# ─────────────────────────────────────────────
# Nó là gì?
#   Endpoint POST /api/auth/register — tạo tài khoản mới.
#   Nhận email + username + password → kiểm tra email chưa dùng
#   → hash password → lưu user vào DB → trả về thông tin user (không có password).
#
# Tại sao có nó?
#   Entry point đầu tiên của user vào hệ thống.
#   status_code=201 (Created) thay vì 200 vì đây là tạo resource mới.
#   response_model=UserOut đảm bảo password KHÔNG BAO GIỜ trả về trong response.
#
# Có thể bỏ không?
#   Không — nếu không có register thì không tạo được tài khoản.
#   Có thể thay bằng OAuth (đăng nhập bằng Google/GitHub) nhưng phức tạp hơn.
# ─────────────────────────────────────────────
@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def register(body: UserRegister, db: AsyncSession = Depends(get_db)):
    # Kiểm tra email đã có chưa — tránh duplicate
    existing = await db.scalar(select(User).where(User.email == body.email))
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    user = User(
        email=body.email,
        username=body.username,
        hashed_password=hash_password(body.password),  # không bao giờ lưu plain text
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)  # reload từ DB để lấy id được DB tự sinh
    return user


# ─────────────────────────────────────────────
# login
# ─────────────────────────────────────────────
# Nó là gì?
#   Endpoint POST /api/auth/login — đăng nhập, nhận JWT token.
#   Nhận email + password → tìm user → verify password → tạo JWT → trả về token.
#
# Tại sao có nó?
#   Sau khi register xong, user cần "xác minh danh tính" để lấy token.
#   Token này dùng cho mọi request sau đó đến protected endpoints.
#
# Lưu ý bảo mật:
#   Không phân biệt "email không tồn tại" vs "password sai" → cùng trả 401.
#   Nếu phân biệt → hacker biết được email nào đã đăng ký.
#
# Có thể bỏ không?
#   Không — đây là cổng vào hệ thống. Không có login thì không có token,
#   không có token thì không dùng được bất kỳ tính năng nào.
# ─────────────────────────────────────────────
@router.post("/login", response_model=Token)
async def login(body: UserLogin, db: AsyncSession = Depends(get_db)):
    user = await db.scalar(select(User).where(User.email == body.email))
    if not user or not verify_password(body.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    return Token(access_token=create_access_token(user.id))
