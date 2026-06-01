from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.config import settings

# ─────────────────────────────────────────────
# engine
# ─────────────────────────────────────────────
# Nó là gì?
#   "Động cơ" kết nối Python đến database. Quản lý connection pool
#   (một bộ connection sẵn sàng, không phải mở/đóng mỗi lần query).
#   create_async_engine = phiên bản async (non-blocking) của engine thông thường.
#
# Tại sao có nó?
#   SQLAlchemy cần engine để biết: kết nối đến database nào? dùng driver nào?
#   echo=settings.debug → khi debug=True thì in SQL query ra terminal để debug.
#
# Có thể thay thế không?
#   Có thể dùng engine đồng bộ (create_engine) nhưng FastAPI async sẽ bị block.
#   Trong production thường đổi DATABASE_URL sang PostgreSQL thay vì SQLite.
# ─────────────────────────────────────────────
engine = create_async_engine(settings.database_url, echo=settings.debug)

# ─────────────────────────────────────────────
# AsyncSessionLocal
# ─────────────────────────────────────────────
# Nó là gì?
#   "Nhà máy" tạo ra các DB session. Mỗi lần gọi AsyncSessionLocal()
#   → tạo ra 1 session mới để thực hiện queries.
#   expire_on_commit=False → sau khi commit, object Python vẫn dùng được
#   (không bị "hết hạn" và cần query lại).
#
# Tại sao có nó?
#   Không tạo session trực tiếp mà qua factory để đảm bảo config nhất quán.
#
# Có thể thay thế không?
#   Không nên tạo session trực tiếp — dùng factory pattern này là chuẩn.
# ─────────────────────────────────────────────
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)


# ─────────────────────────────────────────────
# Base
# ─────────────────────────────────────────────
# Nó là gì?
#   Class cha mà tất cả SQLAlchemy models phải kế thừa.
#   Nó giữ "registry" — danh sách tất cả các model/table đã định nghĩa.
#
# Tại sao có nó?
#   init_db() dùng Base.metadata.create_all để biết cần tạo những table nào.
#   Nếu model không kế thừa Base → SQLAlchemy không biết model đó tồn tại.
#
# Có thể bỏ không?
#   Không. Đây là "hợp đồng" giữa Python models và database tables.
# ─────────────────────────────────────────────
class Base(DeclarativeBase):
    pass


# ─────────────────────────────────────────────
# get_db
# ─────────────────────────────────────────────
# Nó là gì?
#   Generator function (có yield) dùng làm FastAPI dependency.
#   Mỗi request gọi đến → tạo 1 DB session mới → dùng xong tự đóng.
#   async with → đảm bảo session đóng dù có lỗi hay không (như try/finally).
#
# Tại sao có nó?
#   Không nên dùng chung 1 session cho nhiều request — sẽ có conflict.
#   Mỗi request cần session riêng, và session phải được đóng sau khi xong.
#   Dùng Depends(get_db) trong router → FastAPI tự inject session vào.
#
# Có thể bỏ không?
#   Không. Nếu bỏ thì mỗi router phải tự tạo và đóng session — rất dễ quên đóng
#   gây memory leak (session không bao giờ được giải phóng).
# ─────────────────────────────────────────────
async def get_db() -> AsyncSession:
    async with AsyncSessionLocal() as session:
        yield session


# ─────────────────────────────────────────────
# init_db
# ─────────────────────────────────────────────
# Nó là gì?
#   Tạo tất cả tables trong database dựa trên các Model đã định nghĩa.
#   run_sync → chạy hàm đồng bộ (create_all) trong môi trường async.
#   Chỉ tạo table nếu chưa có — không xoá data hiện có.
#
# Tại sao có nó?
#   Lần đầu chạy app → database trống, chưa có table nào.
#   Hàm này tạo đúng cấu trúc table theo định nghĩa trong models/.
#
# Có thể bỏ không?
#   Không nên khi dùng SQLite cho dev. Khi dùng Alembic migrations (production)
#   thì thay hàm này bằng lệnh `alembic upgrade head`.
# ─────────────────────────────────────────────
async def init_db() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
