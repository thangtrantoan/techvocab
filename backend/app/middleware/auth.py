from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.user import User
from app.services.auth_service import decode_token

# ─────────────────────────────────────────────
# bearer
# ─────────────────────────────────────────────
# Nó là gì?
#   HTTPBearer là FastAPI dependency tự động đọc token từ Authorization header.
#   Request có header: "Authorization: Bearer eyJ..." → bearer trích xuất phần "eyJ..."
#
# auto_error=False:
#   Mặc định HTTPBearer trả 403 khi không có token (sai — 403 là "có đăng nhập nhưng không có quyền").
#   auto_error=False → không tự raise lỗi → để get_current_user tự xử lý → trả 401 đúng chuẩn.
#
# Có thể bỏ không?
#   Có thể tự parse header bằng tay nhưng thừa code. HTTPBearer là cách chuẩn.
# ─────────────────────────────────────────────
bearer = HTTPBearer(auto_error=False)


# ─────────────────────────────────────────────
# get_current_user
# ─────────────────────────────────────────────
# Nó là gì?
#   FastAPI dependency — "người gác cổng" cho mọi protected endpoint.
#   Nhận token từ header → decode → lấy user_id → query user từ DB → trả về User object.
#
#   Flow đầy đủ:
#   Request đến → bearer lấy token → decode_token() lấy user_id
#   → query DB tìm user → trả về User object cho router
#
# Tại sao có nó?
#   Mỗi protected endpoint cần biết "ai đang gọi?".
#   Thay vì copy-paste logic decode token vào mỗi router → tách ra 1 dependency
#   dùng chung: Depends(get_current_user).
#
# Có thể bỏ không?
#   Không nên. Bỏ dependency này khỏi router → endpoint đó trở thành public,
#   ai cũng gọi được dù chưa đăng nhập.
# ─────────────────────────────────────────────
async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: AsyncSession = Depends(get_db),
) -> User:
    # Không có token trong header → 401 (chưa đăng nhập)
    if not credentials:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")

    try:
        user_id = decode_token(credentials.credentials)
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    user = await db.scalar(select(User).where(User.id == user_id))
    if not user:
        # Token hợp lệ nhưng user đã bị xoá khỏi DB
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    return user
