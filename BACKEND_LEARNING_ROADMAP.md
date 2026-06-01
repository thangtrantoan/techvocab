# Backend Learning Roadmap — TechVocab

> Mục tiêu: hiểu **tại sao** mỗi thứ tồn tại, không chỉ copy-paste.
> Mỗi topic đều có file thực tế trong project để bạn đọc song song.

---

## Cách dùng file này

- Đánh dấu `[x]` khi hiểu xong 1 topic
- Với mỗi topic: đọc giải thích → mở file tương ứng → tự hỏi "nếu xoá file này thì sao?"
- Không cần học hết level 1 mới qua level 2 — đọc xong thì thực hành luôn

---

## Level 0 — Nền tảng Python cần biết trước

> Nếu chưa biết những thứ này thì code FastAPI sẽ trông như magic.

- [ ] **Python basics**: variables, functions, loops, if/else
- [ ] **Classes & OOP**: `class`, `__init__`, `self`, inheritance
  - Quan trọng vì: SQLAlchemy models đều là class
- [ ] **Type hints**: `def greet(name: str) -> str:`
  - Quan trọng vì: FastAPI dùng type hints để auto-validate và auto-doc
- [ ] **Decorators**: `@something` trên function là gì?
  - Quan trọng vì: `@router.get("/")`, `@app.post("/")` đều là decorator
- [ ] **Async/await**: `async def`, `await`
  - Quan trọng vì: toàn bộ FastAPI + SQLAlchemy trong project này là async
  - Analogy: thay vì đứng đợi nước sôi (blocking), bạn đi làm việc khác rồi quay lại (non-blocking)
- [ ] **Virtual environment**: `python -m venv .venv` + `pip install`
  - Quan trọng vì: cách Python quản lý dependencies, tránh conflict giữa projects

---

## Level 1 — HTTP & API Fundamentals

> Hiểu HTTP trước khi học FastAPI — FastAPI chỉ là wrapper lên HTTP.

- [ ] **HTTP là gì?**
  - Client gửi Request → Server xử lý → Server trả Response
  - Mỗi request có: Method + URL + Headers + Body
- [ ] **HTTP Methods**
  - `GET` — lấy data (đọc), không có body
  - `POST` — tạo mới (gửi data trong body)
  - `PUT/PATCH` — cập nhật
  - `DELETE` — xoá
  - File xem: `backend/app/routers/words.py`
- [ ] **HTTP Status Codes** — server "nói chuyện" qua con số
  - `200` OK, `201` Created, `204` No Content
  - `400` Bad Request (lỗi từ client), `401` Unauthorized, `404` Not Found
  - `500` Internal Server Error (lỗi từ server)
  - File xem: `backend/app/routers/auth.py` — xem các `status_code=`
- [ ] **Request & Response Body** — data đi lại dạng JSON
- [ ] **Headers** — metadata đi kèm request (VD: Authorization header chứa JWT)
- [ ] **REST API** — quy ước đặt tên URL
  - `GET /api/words` — lấy list
  - `POST /api/words` — tạo mới
  - `GET /api/words/42` — lấy 1 word có id=42
  - `DELETE /api/words/42` — xoá word id=42

---

## Level 2 — FastAPI Core

> File chính: `backend/app/main.py`, toàn bộ `routers/`

- [ ] **FastAPI app instance**
  ```python
  app = FastAPI()  # tạo 1 app
  ```
  - `main.py` là nơi khởi động app, kết nối tất cả routers

- [ ] **Router** — nhóm endpoints liên quan lại
  ```python
  router = APIRouter()
  app.include_router(router, prefix="/api/words")
  ```
  - Tại sao cần router thay vì để hết trong main.py?
    → Tách code ra file nhỏ, dễ maintain hơn
  - File xem: `routers/words.py`, `routers/articles.py`

- [ ] **Path & Query parameters**
  ```python
  @router.get("/{word_id}")          # path param — bắt buộc, trong URL
  async def get_word(word_id: int):  # FastAPI tự parse int

  @router.get("/")
  async def list_words(category: str | None = None):  # query param — optional, sau ?
  # GET /words?category=backend
  ```

- [ ] **Request Body với Pydantic**
  ```python
  @router.post("/")
  async def create_word(body: WordCreate):  # FastAPI tự parse JSON → WordCreate object
  ```

- [ ] **Dependency Injection — `Depends()`**
  - Đây là concept quan trọng nhất của FastAPI
  - Thay vì mỗi function tự lo lấy DB connection, JWT decode... → inject vào
  ```python
  async def get_word(
      db: AsyncSession = Depends(get_db),        # inject DB session
      user: User = Depends(get_current_user),    # inject current user
  ):
  ```
  - File xem: mọi function trong `routers/` đều dùng `Depends()`

- [ ] **Lifespan** — chạy code khi app start/stop
  ```python
  @asynccontextmanager
  async def lifespan(app):
      await init_db()   # chạy khi start
      yield
      # cleanup khi stop
  ```
  - File xem: `main.py` lines đầu

- [ ] **CORS** — tại sao cần?
  - Browser chặn request từ `localhost:3000` đến `localhost:8000` (khác port = khác origin)
  - `CORSMiddleware` cho phép frontend gọi backend
  - File xem: `main.py` — `app.add_middleware(...)`

- [ ] **Auto-generated docs**
  - FastAPI tự tạo Swagger UI tại `/docs`
  - Không cần viết docs thủ công — type hints + Pydantic làm hết

---

## Level 3 — Pydantic (Data Validation)

> File chính: `backend/app/schemas/`

- [ ] **Tại sao cần Pydantic?**
  - User gửi JSON string → Python cần parse thành object có kiểu dữ liệu rõ ràng
  - Pydantic tự validate, tự báo lỗi nếu sai format
  - Không cần viết `if not data.get("email"): raise Error(...)` thủ công

- [ ] **BaseModel**
  ```python
  class WordCreate(BaseModel):
      term: str           # bắt buộc
      category: str = "general"  # có default = optional
      difficulty: int = 1
  ```

- [ ] **model_config = {"from_attributes": True}**
  - Cho phép Pydantic đọc từ SQLAlchemy object (không chỉ dict)
  - File xem: `schemas/user.py` — `UserOut`

- [ ] **Schemas vs Models — phân biệt rõ ràng**
  ```
  WordCreate  → data người dùng GỬI LÊN (request body)
  WordOut     → data server TRẢ VỀ (response)
  Word        → SQLAlchemy model, cấu trúc trong DATABASE
  ```
  - Tại sao tách? `UserCreate` có `password`, `UserOut` không được có `password`

---

## Level 4 — SQLAlchemy & Database

> File chính: `backend/app/database.py`, `backend/app/models/`

- [ ] **ORM là gì?**
  - Object-Relational Mapper — viết Python class thay vì SQL thuần
  - SQLAlchemy dịch Python → SQL
  ```python
  # Thay vì: INSERT INTO words (term, definition) VALUES (...)
  word = Word(term="middleware", definition="...")
  db.add(word)
  await db.commit()
  ```

- [ ] **DeclarativeBase + Mapped columns**
  ```python
  class Word(Base):
      __tablename__ = "words"           # tên table trong DB
      id: Mapped[int] = mapped_column(primary_key=True)
      term: Mapped[str] = mapped_column(String(200))
  ```

- [ ] **Relationships — bảng liên kết nhau**
  ```python
  # User có nhiều UserWordProgress
  progress: Mapped[list["UserWordProgress"]] = relationship(back_populates="user")
  ```
  - File xem: `models/user.py` và `models/progress.py`

- [ ] **Async DB session**
  - `AsyncSession` — non-blocking DB queries
  - `get_db()` — generator trả về session, tự đóng khi xong
  - File xem: `database.py`

- [ ] **SQLAlchemy queries**
  ```python
  # SELECT * FROM words WHERE category = 'backend'
  result = await db.scalars(select(Word).where(Word.category == category))
  words = result.all()

  # SELECT * FROM words WHERE id = 42
  word = await db.get(Word, 42)
  ```
  - File xem: `routers/words.py`, `routers/quiz.py`

- [ ] **Transactions**
  ```python
  db.add(word)       # stage thay đổi (chưa lưu)
  await db.commit()  # lưu vào DB
  await db.refresh(word)  # reload từ DB (để lấy id tự sinh)
  ```

- [ ] **Alembic — Database migrations**
  - Khi bạn thêm column mới vào model → cần "migrate" DB để sync
  - Giống `git` nhưng cho database schema
  - (Phase 2 — chưa cần ngay)

---

## Level 5 — Authentication & Security

> File chính: `backend/app/services/auth_service.py`, `backend/app/middleware/auth.py`

- [ ] **Tại sao cần auth?**
  - Không có auth → ai cũng gọi được API của bạn
  - Quiz progress phải gắn với đúng user

- [ ] **Password hashing — bcrypt**
  - Không bao giờ lưu plain text password
  - bcrypt hash: `"mypassword"` → `"$2b$12$...random string..."`
  - Không thể reverse hash → chỉ verify được (so sánh 2 hash)
  ```python
  hash_password("mypassword")  → hash string
  verify_password("mypassword", hash_string)  → True/False
  ```
  - File xem: `services/auth_service.py`

- [ ] **JWT — JSON Web Token**
  - Sau khi login thành công → server tạo token và trả về
  - Token = encoded JSON có chứa `user_id` + `expiry time`
  - Mọi request sau đó → client gửi token trong header
  - Server decode token → biết đây là ai
  ```
  Header: Authorization: Bearer eyJhbGci...
  ```
  - Token không lưu trong DB → stateless, scale tốt

- [ ] **Bearer token flow**
  ```
  1. POST /auth/login {email, password}
  2. Server verify → tạo JWT → trả về {"access_token": "..."}
  3. Client lưu token (localStorage)
  4. Mọi request sau: gửi kèm header Authorization: Bearer <token>
  5. middleware/auth.py decode token → lấy user_id → query user từ DB
  ```

- [ ] **HTTPBearer + Depends()**
  - `get_current_user` là dependency — inject vào mọi protected route
  - File xem: `middleware/auth.py`, bất kỳ router nào có `Depends(get_current_user)`

---

## Level 6 — Business Logic & Algorithms

> File chính: `backend/app/services/`

- [ ] **SM-2 Spaced Repetition Algorithm**
  - Thuật toán ghi nhớ từ vựng hiệu quả nhất (Anki dùng)
  - Ý tưởng: từ bạn nhớ tốt → hỏi lại sau nhiều ngày; từ hay quên → hỏi lại sớm
  - Input: `quality` (0-5, bạn nhớ tốt đến đâu)
  - Output: `interval_days` (bao nhiêu ngày sau hỏi lại), `easiness_factor`
  - File xem: `services/spaced_repetition.py` — chỉ ~30 dòng, đọc được hết

- [ ] **Service layer — tại sao tách ra?**
  - Router = nhận request, trả response
  - Service = logic phức tạp
  - Nếu để hết trong router → file quá dài, không test được riêng lẻ
  - `services/spaced_repetition.py` không biết gì về FastAPI → test pure Python

---

## Level 7 — Claude AI Integration

> File chính: `backend/app/services/claude_service.py`, `backend/app/routers/claude.py`

- [ ] **Anthropic SDK**
  ```python
  client = anthropic.Anthropic(api_key="...")
  message = client.messages.create(
      model="claude-sonnet-4-6",
      max_tokens=2048,
      messages=[{"role": "user", "content": "your prompt"}]
  )
  result = message.content[0].text
  ```

- [ ] **Prompt Engineering**
  - Cách viết prompt để Claude trả về đúng format (JSON)
  - File xem: `services/claude_service.py` — hàm `generate_quiz_questions()`
  - Chú ý: prompt yêu cầu "Return ONLY the JSON array, no other text"

- [ ] **Structured output**
  - Claude trả về text → `json.loads()` → Python dict → Pydantic object
  - File xem: `claude_service.py` — lines cuối của `generate_quiz_questions()`

- [ ] **API key management**
  - Không bao giờ hardcode API key trong code
  - Luôn đọc từ environment variable (`.env` file)
  - File xem: `config.py` — `anthropic_api_key: str = ""`

---

## Level 8 — Testing

> File chính: `backend/tests/`

- [ ] **Tại sao cần tests?**
  - Code chạy hôm nay không có nghĩa là chạy đúng sau khi bạn sửa
  - Test = "hợp đồng" — cam kết code làm đúng điều gì

- [ ] **pytest basics**
  ```python
  def test_something():
      result = my_function(input)
      assert result == expected_output
  ```

- [ ] **Test pure logic trước** (không cần DB, không cần HTTP)
  - File xem: `tests/test_spaced_repetition.py` — test SM-2 algorithm
  - Chạy: `pytest tests/test_spaced_repetition.py -v`

- [ ] **Test API endpoints** (cần fake HTTP client)
  - `httpx.AsyncClient` + `TestClient` của FastAPI
  - (Phase 2)

---

## Level 9 — Dev Tools & Workflow

- [ ] **uvicorn** — ASGI server chạy FastAPI
  ```
  uvicorn app.main:app --reload
  #        ^module  ^object  ^tự restart khi file thay đổi
  ```

- [ ] **Swagger UI** — `/docs`
  - Test API không cần Postman, không cần frontend
  - FastAPI tự generate từ code của bạn

- [ ] **Environment variables & `.env`**
  - Config thay đổi theo môi trường (dev vs production)
  - Không commit `.env` lên git (chứa secrets)
  - `.env.example` = template không chứa values thật

- [ ] **Docker** (Optional — hiểu sau)
  - Đóng gói app + dependencies thành 1 container
  - "Chạy được trên máy tôi" → "chạy được ở mọi nơi"

---

## Learning Path gợi ý

```
Tuần 1: Level 0 + 1 (Python async, HTTP basics)
         → Chạy backend, gọi thử API qua Swagger /docs

Tuần 2: Level 2 + 3 (FastAPI + Pydantic)
         → Đọc routers/words.py từ đầu đến cuối, hiểu từng dòng

Tuần 3: Level 4 (Database + SQLAlchemy)
         → Thêm 1 field mới vào Word model, trace xem cần sửa những file nào

Tuần 4: Level 5 (Auth)
         → Trace flow login: từ POST /auth/login → JWT → protected route

Tuần 5: Level 6 + 7 (SM-2 + Claude)
         → Đọc spaced_repetition.py, test tay trên /docs

Ongoing: Level 8 (Tests) — viết 1 test mỗi khi thêm feature mới
```

---

## Câu hỏi để tự kiểm tra mình hiểu chưa

Sau mỗi level, thử trả lời không cần nhìn code:

- Level 1: Sự khác nhau giữa GET và POST là gì? 401 vs 404 nghĩa là gì?
- Level 2: `Depends()` trong FastAPI dùng để làm gì?
- Level 3: Tại sao `UserOut` không có field `password` dù `User` model có?
- Level 4: Sự khác nhau giữa `db.add()` và `db.commit()`?
- Level 5: Tại sao không lưu plain text password vào database?
- Level 6: SM-2 quyết định gì dựa trên `quality` score?
- Level 7: Tại sao không hardcode API key trực tiếp trong code?
