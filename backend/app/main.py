from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import init_db
from app.routers import articles, auth, claude, quiz, words


# ─────────────────────────────────────────────
# lifespan
# ─────────────────────────────────────────────
# Nó là gì?
#   Hàm đặc biệt chạy code KHI APP KHỞI ĐỘNG và KHI APP TẮT.
#   @asynccontextmanager biến hàm thành "context manager" — phần trước yield
#   chạy lúc start, phần sau yield chạy lúc shutdown.
#
# Tại sao có nó?
#   Cần tạo tables trong database trước khi nhận bất kỳ request nào.
#   Nếu không có → app chạy nhưng gọi API sẽ lỗi vì chưa có table.
#
# Có thể bỏ không?
#   Không nên. Nếu bỏ thì phải chạy init_db() thủ công trước mỗi lần deploy.
#   Khi dùng Alembic (migration tool) thì lifespan sẽ gọi migrate thay vì create_all.
# ─────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(title=settings.app_name, debug=settings.debug, lifespan=lifespan)

# ─────────────────────────────────────────────
# CORSMiddleware
# ─────────────────────────────────────────────
# Nó là gì?
#   Middleware = lớp chặn giữa request và handler, chạy với MỌI request.
#   CORS (Cross-Origin Resource Sharing) = chính sách browser ngăn trang web
#   ở domain này gọi API ở domain khác mà không được phép.
#
# Tại sao có nó?
#   Frontend chạy ở localhost:3000, backend ở localhost:8000.
#   Browser coi đây là 2 "origin" khác nhau (khác port = khác origin).
#   Không có middleware này → browser tự chặn request từ frontend, không gửi được.
#
# Có thể bỏ không?
#   Không được nếu frontend và backend chạy ở domain/port khác nhau.
#   Nếu serve cả FE và BE từ cùng 1 server cùng port thì mới không cần.
# ─────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─────────────────────────────────────────────
# include_router
# ─────────────────────────────────────────────
# Nó là gì?
#   Gắn từng nhóm routes (endpoints) vào app chính, với prefix chung.
#   Ví dụ: words.router có @router.get("/") → sau khi include với prefix="/api/words"
#   thì URL thực tế sẽ là GET /api/words/
#
# Tại sao có nó?
#   Tách code ra nhiều file nhỏ theo chức năng thay vì nhét hết vào main.py.
#   Nếu không dùng router → main.py sẽ có hàng trăm dòng, không thể maintain.
#
# Có thể bỏ không?
#   Không bỏ được — đây là cách FastAPI tổ chức code. Có thể viết tất cả
#   endpoint thẳng trong main.py nhưng rất tệ về mặt tổ chức code.
# ─────────────────────────────────────────────
app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(words.router, prefix="/api/words", tags=["words"])
app.include_router(articles.router, prefix="/api/articles", tags=["articles"])
app.include_router(quiz.router, prefix="/api/quiz", tags=["quiz"])
app.include_router(claude.router, prefix="/api/claude", tags=["claude"])


# ─────────────────────────────────────────────
# health
# ─────────────────────────────────────────────
# Nó là gì?
#   Endpoint kiểm tra app có đang chạy không. Gọi GET /health → nhận {"status": "ok"}.
#
# Tại sao có nó?
#   DevOps / Docker / cloud services thường ping endpoint này định kỳ để biết
#   app còn sống không (health check). Nếu không trả về 200 → restart container.
#
# Có thể bỏ không?
#   Được, app vẫn chạy bình thường. Nhưng mất đi khả năng auto-restart khi crash.
# ─────────────────────────────────────────────
@app.get("/health")
async def health():
    return {"status": "ok"}
