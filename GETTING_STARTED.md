# Hướng dẫn chạy TechVocab

> Có 2 cách chạy: **Thường** (chạy trực tiếp trên máy) hoặc **Docker** (đóng gói).
> Người mới nên chạy theo cách Thường trước — dễ debug hơn.

---

## Yêu cầu cài sẵn

| Công cụ | Kiểm tra | Tải về |
|---|---|---|
| Python 3.11+ | `python --version` | python.org |
| Node.js 20+ | `node --version` | nodejs.org |
| Git | `git --version` | git-scm.com |
| Docker (tuỳ chọn) | `docker --version` | docker.com |

---

## Cách 1 — Chạy thường (Recommended cho mới bắt đầu)

### Bước 1 — Chuẩn bị Backend

```powershell
# Di chuyển vào thư mục backend
cd e:\MY_ASSETS\Work\build_base\techvocab\backend

# Tạo virtual environment — "hộp cách ly" thư viện Python cho project này
# Không dùng venv → thư viện cài chung với cả máy, dễ conflict
python -m venv .venv

# Kích hoạt venv (Windows PowerShell)
.venv\Scripts\activate
# Dấu hiệu kích hoạt thành công: terminal hiện (.venv) ở đầu dòng

# Cài thư viện từ requirements.txt
pip install -r requirements.txt
```

### Bước 2 — Tạo file .env cho Backend

```powershell
# Copy file mẫu
copy .env.example .env
```

Mở file `.env` vừa tạo, điền vào:

```env
APP_NAME=TechVocab API
DEBUG=true

DATABASE_URL=sqlite+aiosqlite:///./techvocab.db

SECRET_KEY=any-random-long-string-here-change-me
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440

# Lấy tại: console.anthropic.com → API Keys
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxxxxx
CLAUDE_MODEL=claude-sonnet-4-6
```

> **Lưu ý:** `SECRET_KEY` có thể là bất kỳ chuỗi nào, càng dài càng tốt.
> Không có `ANTHROPIC_API_KEY` thì các tính năng AI sẽ lỗi, phần còn lại vẫn chạy bình thường.

### Bước 3 — Chạy Backend

```powershell
# Vẫn trong thư mục backend, venv đã active
uvicorn app.main:app --reload

# --reload: tự restart khi bạn sửa code (chỉ dùng khi dev)
```

Kết quả thành công trông như này:
```
INFO:     Started server process [12345]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

Kiểm tra backend đang chạy:
- Swagger UI (test API không cần frontend): http://localhost:8000/docs
- Health check: http://localhost:8000/health → `{"status": "ok"}`

---

### Bước 4 — Chuẩn bị Frontend

Mở terminal mới (giữ terminal backend chạy):

```powershell
cd e:\MY_ASSETS\Work\build_base\techvocab\frontend

# Cài thư viện Node.js
npm install
```

### Bước 5 — Tạo file .env.local cho Frontend

```powershell
copy .env.example .env.local
```

Nội dung file `.env.local`:
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

> **Tại sao NEXT_PUBLIC_?**
> Biến Next.js mặc định chỉ có ở server. Prefix `NEXT_PUBLIC_` expose sang browser
> để frontend có thể gọi API trực tiếp.

### Bước 6 — Chạy Frontend

```powershell
npm run dev
```

Kết quả thành công:
```
▲ Next.js 15.1.0
- Local: http://localhost:3000
- Ready in 1.2s
```

Mở http://localhost:3000 → thấy trang TechVocab.

---

### Tóm tắt — 2 terminal chạy song song

```
Terminal 1 (Backend)              Terminal 2 (Frontend)
─────────────────────             ─────────────────────
cd techvocab/backend              cd techvocab/frontend
.venv\Scripts\activate            npm install
uvicorn app.main:app --reload     npm run dev

→ http://localhost:8000           → http://localhost:3000
→ /docs (Swagger)
```

---

### Chạy Tests

```powershell
# Trong thư mục backend, venv đã active
cd e:\MY_ASSETS\Work\build_base\techvocab\backend

# Chạy tất cả tests
pytest

# Chạy với output chi tiết (in tên từng test)
pytest -v

# Chạy 1 file test cụ thể
pytest tests/test_spaced_repetition.py -v
```

Kết quả mong đợi:
```
tests/test_spaced_repetition.py::test_first_correct_answer   PASSED
tests/test_spaced_repetition.py::test_second_correct_answer  PASSED
tests/test_spaced_repetition.py::test_wrong_answer_resets    PASSED
tests/test_spaced_repetition.py::test_easiness_factor_minimum PASSED

4 passed in 0.12s
```

---

## Cách 2 — Docker

> Docker đóng gói app + dependencies vào container — chạy được mọi nơi,
> không cần cài Python hay Node.js trên máy.

### Yêu cầu
- Docker Desktop đang chạy (kiểm tra: `docker --version`)

### Bước 1 — Tạo file .env cho Backend

```powershell
cd e:\MY_ASSETS\Work\build_base\techvocab\backend
copy .env.example .env
# Điền ANTHROPIC_API_KEY và SECRET_KEY vào .env (giống Cách 1)
```

### Bước 2 — Tạo file .env.local cho Frontend

```powershell
cd e:\MY_ASSETS\Work\build_base\techvocab\frontend
copy .env.example .env.local
# NEXT_PUBLIC_API_URL=http://localhost:8000
```

### Bước 3 — Build và chạy

```powershell
# Chạy từ thư mục gốc techvocab/
cd e:\MY_ASSETS\Work\build_base\techvocab

# Build image và chạy cả backend + frontend cùng lúc
docker-compose up --build

# Lần đầu: build image mất 2-5 phút
# Lần sau (không có thay đổi Dockerfile): dùng cache, nhanh hơn
```

### Bước 4 — Kiểm tra

Giống Cách 1:
- Backend: http://localhost:8000/docs
- Frontend: http://localhost:3000

### Các lệnh Docker thường dùng

```powershell
# Chạy ở background (không block terminal)
docker-compose up --build -d

# Xem logs
docker-compose logs -f            # tất cả services
docker-compose logs -f backend    # chỉ backend
docker-compose logs -f frontend   # chỉ frontend

# Dừng app
docker-compose down

# Dừng và xoá volumes (reset database)
docker-compose down -v

# Rebuild 1 service cụ thể sau khi sửa code
docker-compose up --build backend
```

---

## So sánh 2 cách

| | Cách Thường | Docker |
|---|---|---|
| Phù hợp khi | Đang dev, debug | Demo, deploy |
| Setup | Cần cài Python + Node | Chỉ cần Docker |
| Debug | Dễ — xem log trực tiếp | Khó hơn — phải `docker logs` |
| Tốc độ khởi động | Nhanh | Chậm hơn (build image) |
| Code thay đổi | `--reload` tự restart | Cần rebuild image |
| Database | File `.db` trong backend/ | Nằm trong container |

---

## Lỗi thường gặp

### Backend không start được

```
ModuleNotFoundError: No module named 'fastapi'
```
→ Chưa kích hoạt venv hoặc chưa `pip install`
```powershell
.venv\Scripts\activate
pip install -r requirements.txt
```

---

```
sqlalchemy.exc.OperationalError: no such table: users
```
→ Database chưa có tables. Thường tự fix khi restart — `init_db()` chạy khi app start.
Nếu vẫn lỗi: xoá file `techvocab.db` rồi restart.

---

```
ValueError: ANTHROPIC_API_KEY is empty
```
→ Chưa điền API key trong `.env`. Các tính năng AI sẽ lỗi.
Tính năng không dùng AI (words, quiz) vẫn hoạt động bình thường.

---

### Frontend không hiển thị data

```
AxiosError: Network Error
```
→ Backend chưa chạy hoặc sai URL.
Kiểm tra: backend đang chạy tại `http://localhost:8000` chưa?
Kiểm tra file `.env.local`: `NEXT_PUBLIC_API_URL=http://localhost:8000`

---

```
401 Unauthorized
```
→ Chưa đăng nhập hoặc token hết hạn.
Vào http://localhost:3000/login → đăng nhập lại.

---

### Docker lỗi

```
Error: Cannot connect to the Docker daemon
```
→ Docker Desktop chưa mở. Mở Docker Desktop rồi thử lại.

---

```
port is already allocated
```
→ Port 8000 hoặc 3000 đang có process khác dùng.
```powershell
# Xem process đang dùng port 8000
netstat -ano | findstr :8000
# Kill process đó hoặc đổi port trong docker-compose.yml
```

---

## Workflow phát triển hàng ngày

```
1. Mở terminal → cd techvocab/backend → .venv\Scripts\activate
2. Mở terminal khác → cd techvocab/frontend
3. Chạy: uvicorn app.main:app --reload  (terminal 1)
4. Chạy: npm run dev                    (terminal 2)
5. Mở http://localhost:3000 trên browser
6. Sửa code → lưu → app tự reload
7. Dùng http://localhost:8000/docs để test API riêng nếu cần
```
