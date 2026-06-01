# Khung Backend — TechVocab

> Đọc file này để hiểu toàn bộ backend được ghép lại như thế nào.
> Mỗi layer có nhiệm vụ riêng, không layer nào làm việc của layer khác.

---

## Sơ đồ tổng quan

```
Internet / Frontend (Next.js)
        │
        │  HTTP Request (GET, POST, DELETE...)
        ▼
┌─────────────────────────────────────────────────┐
│                   main.py                        │
│           Cổng vào — khởi động app,              │
│           gắn tất cả routers, cấu hình CORS      │
└──────────────┬──────────────────────────────────┘
               │
               │ điều hướng theo URL prefix
               ▼
┌─────────────────────────────────────────────────┐
│                  ROUTERS/                        │
│   auth.py  words.py  articles.py  quiz.py        │
│               claude.py                          │
│                                                  │
│   Nhận request → validate → gọi service          │
│   → trả response                                 │
└──────┬────────────────┬────────────────┬─────────┘
       │                │                │
       ▼                ▼                ▼
┌──────────┐   ┌─────────────────┐  ┌───────────┐
│MIDDLEWARE│   │    SERVICES/    │  │  SCHEMAS/ │
│          │   │                 │  │           │
│ auth.py  │   │ auth_service.py │  │ user.py   │
│          │   │ spaced_rep...py │  │ word.py   │
│ Kiểm tra │   │ claude_svc.py   │  │ article.py│
│ JWT token│   │                 │  │ quiz.py   │
│ trước khi│   │ Business logic  │  │           │
│ vào route│   │ phức tạp        │  │ Validate  │
└──────────┘   └────────┬────────┘  │ data vào/ │
                        │           │ ra API    │
                        ▼           └───────────┘
               ┌─────────────────┐
               │    MODELS/      │
               │                 │
               │ user.py         │
               │ word.py         │
               │ article.py      │
               │ progress.py     │
               │                 │
               │ Cấu trúc table  │
               │ trong database  │
               └────────┬────────┘
                        │
                        ▼
               ┌─────────────────┐
               │   database.py   │
               │                 │
               │ Kết nối DB,     │
               │ tạo tables,     │
               │ cấp session     │
               └────────┬────────┘
                        │
                        ▼
               ┌─────────────────┐
               │  techvocab.db   │
               │   (SQLite)      │
               └─────────────────┘
```

---

## 7 Layer — mỗi cái làm gì

### 1. `config.py` — Cấu hình trung tâm
```
config.py
```
- Đọc toàn bộ settings từ file `.env`
- Mọi file khác import `settings` từ đây thay vì đọc `.env` trực tiếp
- Thay đổi config → chỉ cần sửa `.env`, không đụng vào code

```python
# Các file khác dùng như này:
from app.config import settings
print(settings.anthropic_api_key)
```

---

### 2. `database.py` — Kết nối Database
```
database.py
```
- Tạo engine kết nối đến SQLite
- Cung cấp `get_db()` — dependency tạo session cho mỗi request
- Cung cấp `init_db()` — tạo tables khi app khởi động
- `Base` — class cha mà tất cả models phải kế thừa

```
Mỗi request → get_db() tạo session mới → dùng xong tự đóng
```

---

### 3. `models/` — Cấu trúc Database
```
models/
├── user.py       → table "users"
├── word.py       → table "words"
├── article.py    → table "articles"
└── progress.py   → table "user_word_progress"
```
- Mỗi class = 1 table trong database
- Mỗi field trong class = 1 column trong table
- SQLAlchemy dịch Python class → SQL CREATE TABLE

```
models/ nói: "database trông như thế này"
database.py nói: "OK tôi sẽ tạo đúng như vậy"
```

---

### 4. `schemas/` — Hợp đồng API
```
schemas/
├── user.py     → UserRegister, UserLogin, UserOut, Token
├── word.py     → WordCreate, WordOut, WordWithProgress
├── article.py  → ArticleCreate, ArticleOut
└── quiz.py     → QuizQuestion, QuizSubmit, QuizResult
```
- Định nghĩa data đi vào (request) và đi ra (response) qua API
- Pydantic tự validate — sai format → 422 Unprocessable Entity
- **Khác với models:** schemas là "hình dạng JSON", models là "hình dạng DB"

```
UserRegister (schema) → có password    ← user GỬI LÊN
UserOut      (schema) → không password ← server TRẢ VỀ
User         (model)  → hashed_password ← lưu trong DB
```

---

### 5. `services/` — Logic nghiệp vụ
```
services/
├── auth_service.py        → hash/verify password, tạo/decode JWT
├── spaced_repetition.py   → thuật toán SM-2
└── claude_service.py      → gọi Claude API
```
- Chứa logic phức tạp, tách khỏi router
- Không biết gì về HTTP, không import FastAPI
- Có thể test độc lập không cần chạy server

```
Router hỏi: "user nhớ từ này với quality=4, làm gì tiếp theo?"
Service trả lời: "ôn lại sau 6 ngày, easiness_factor = 2.6"
Router không cần biết tính như thế nào — đó là việc của service
```

---

### 6. `middleware/` — Bảo vệ cổng vào
```
middleware/
└── auth.py → get_current_user()
```
- Chạy TRƯỚC KHI vào router handler
- Kiểm tra JWT token có hợp lệ không
- Nếu có → inject User object vào router
- Nếu không → trả 401 ngay, không chạy code router

```
Request → middleware kiểm tra token → OK → router xử lý
                                    → Fail → 401 Unauthorized
```

---

### 7. `routers/` — Xử lý Request/Response
```
routers/
├── auth.py      → POST /api/auth/register, /login
├── words.py     → GET/POST/DELETE /api/words
├── articles.py  → GET/POST /api/articles
├── quiz.py      → GET /api/quiz/due, POST /api/quiz/submit
└── claude.py    → POST /api/claude/...
```
- Điểm kết nối giữa HTTP và Python code
- Nhận request → validate bằng schema → gọi service hoặc DB trực tiếp → trả response
- Mỗi file = 1 nhóm tính năng liên quan

---

## Luồng 1 Request — ví dụ thực tế

### User thêm từ mới: `POST /api/words`

```
1. Request đến main.py
   Body: {"term": "middleware", "definition": "..."}
   Header: Authorization: Bearer eyJ...

2. main.py → điều hướng đến routers/words.py

3. routers/words.py nhận request
   │
   ├── Depends(get_db) → database.py tạo DB session
   │
   └── Depends(get_current_user) → middleware/auth.py
           │
           ├── HTTPBearer lấy token từ header
           ├── decode_token() → lấy user_id = 42
           └── query DB → tìm User có id=42 → trả về User object

4. Pydantic tự parse body JSON → WordCreate object
   Kiểm tra: có đủ field không? đúng kiểu không?
   → Sai → 422 tự động, không vào đến handler

5. Handler create_word() chạy:
   word = Word(term="middleware", definition="...")
   db.add(word)
   await db.commit()
   await db.refresh(word)

6. FastAPI serialize Word object → JSON theo WordOut schema
   → Không có field nhạy cảm nào

7. Trả về 201 Created + JSON
   {"id": 15, "term": "middleware", "definition": "...", ...}
```

---

## Quan hệ giữa các file

```
main.py
  └── import routers/auth.py, words.py, articles.py, quiz.py, claude.py
        └── import middleware/auth.py (get_current_user)
        └── import schemas/          (validate data)
        └── import models/           (query database)
        └── import services/         (business logic)
              └── import config.py   (API keys, settings)
        └── import database.py       (get_db)
              └── import config.py   (DATABASE_URL)
              └── import models/     (Base.metadata → biết có những table nào)
```

---

## Quy tắc thêm tính năng mới

Ví dụ muốn thêm tính năng **"ghi chú cho từ vựng"**:

```
Bước 1: models/word.py      → thêm field notes: Mapped[str]
Bước 2: schemas/word.py     → thêm notes vào WordCreate và WordOut
Bước 3: routers/words.py    → thêm endpoint PATCH /words/{id}/notes
Bước 4: (optional)           → thêm service nếu logic phức tạp
```

Không cần đụng vào: `main.py`, `database.py`, `middleware/`, `config.py`

---

## Files không phải Python nhưng quan trọng

| File | Vai trò |
|---|---|
| `.env` | Chứa secrets (API key, DB URL) — không commit lên git |
| `.env.example` | Template của .env — commit được, không có value thật |
| `requirements.txt` | Danh sách thư viện cần cài — ai clone repo cũng chạy `pip install -r requirements.txt` |
| `Dockerfile` | Hướng dẫn đóng gói app thành Docker container |
