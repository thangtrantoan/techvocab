# Kết nối PostgreSQL cho TechVocab

> Hướng dẫn thực tế — chạy từng lệnh, thấy kết quả ngay.
> Có 2 cách: **Docker/WSL** (nhanh, không cần cài gì thêm) hoặc **Local** (cài PostgreSQL thẳng lên máy).

---

## PostgreSQL khác SQLite thế nào?

```
SQLite                              PostgreSQL
──────                              ──────────
File .db nằm trong thư mục         Server chạy riêng, lắng nghe port 5432
Không cần cài gì                   Cần cài / chạy server trước
Chỉ 1 writer tại 1 thời điểm      Nhiều kết nối đồng thời
Phù hợp: dev, học, app nhỏ        Phù hợp: production, nhiều user
Driver: aiosqlite                  Driver: asyncpg
URL: sqlite+aiosqlite:///file.db   URL: postgresql+asyncpg://user:pass@host:port/db
```

---

## Cách 1 — Docker / WSL (Recommended)

> **Không cần tạo user hay database thủ công.**
> PostgreSQL image tự động tạo user, database, và gán quyền
> khi đọc các biến `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` trong `docker-compose.yml`.

### Tại sao không cần tạo user/database?

Nhìn vào `docker-compose.yml`:

```yaml
db:
  image: postgres:16-alpine
  environment:
    POSTGRES_DB: techvocab          # ← tự tạo database tên này
    POSTGRES_USER: techvocab_user   # ← tự tạo user này
    POSTGRES_PASSWORD: techvocab_pass  # ← tự set password này
```

Khi container `db` khởi động lần đầu, image `postgres:16-alpine` tự:
1. Kết nối vào PostgreSQL bằng user `postgres` (superuser mặc định)
2. Chạy các lệnh SQL tương đương bên dưới
3. Đóng kết nối — tất cả xảy ra trong container, bạn không nhìn thấy

```
[Docker tự làm, bạn không cần gõ]

psql -U postgres      ← kết nối vào trước (Docker tự làm bước này)

CREATE USER techvocab_user WITH PASSWORD 'techvocab_pass';
CREATE DATABASE techvocab OWNER techvocab_user;
GRANT ALL PRIVILEGES ON DATABASE techvocab TO techvocab_user;
```

**Bạn không cần gõ bất kỳ lệnh nào trong số đó.** Docker làm hết khi đọc 3 biến `POSTGRES_*`.

---

### Bước 1 — Cập nhật file .env

Mở `backend/.env`, **comment** dòng SQLite và **uncomment** dòng PostgreSQL:

```env
APP_NAME=TechVocab API
DEBUG=true

# SQLite — comment lại
# DATABASE_URL=sqlite+aiosqlite:///./techvocab.db

# PostgreSQL — bỏ comment dòng này
DATABASE_URL=postgresql+asyncpg://techvocab_user:techvocab_pass@db:5432/techvocab

SECRET_KEY=your-secret-key-change-me
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440

ANTHROPIC_API_KEY=sk-ant-...
CLAUDE_MODEL=claude-sonnet-4-6
```

> `@db` trong URL = tên service trong `docker-compose.yml`, không phải `localhost`.
> Docker tự resolve `db` → IP nội bộ của container PostgreSQL.

### Bước 2 — Chạy Docker Compose (từ WSL hoặc PowerShell)

```bash
# WSL (Ubuntu/Debian terminal)
cd /mnt/e/MY_ASSETS/Work/build_base/techvocab
docker compose up --build
```

```powershell
# Hoặc PowerShell trên Windows
cd e:\MY_ASSETS\Work\build_base\techvocab
docker compose up --build
```

> `docker compose` (có dấu cách) = phiên bản mới.
> `docker-compose` (có gạch ngang) = phiên bản cũ, vẫn dùng được.

### Bước 3 — Quan sát logs khi khởi động

Bạn sẽ thấy thứ tự này:

```
techvocab-db-1       | PostgreSQL init process complete; ready for start up.
techvocab-db-1       | database system is ready to accept connections
techvocab-backend-1  | INFO:     Started server process
techvocab-backend-1  | INFO:     Application startup complete.
techvocab-backend-1  | INFO:     Uvicorn running on http://0.0.0.0:8000
```

> `depends_on: condition: service_healthy` trong `docker-compose.yml` đảm bảo
> backend chỉ start SAU KHI PostgreSQL sẵn sàng nhận kết nối.

### Bước 4 — Kiểm tra kết nối thành công

```bash
# Health check — backend đang chạy
curl http://localhost:8000/health
# {"status":"ok"}
```

Để vào PostgreSQL và xem tables, dùng `docker compose exec` —
**không dùng `psql` trực tiếp trong WSL** (WSL không có psql, không cần cài):

```bash
# "exec db" = chạy lệnh bên trong container db (container đó đã có psql sẵn)
docker compose exec db psql -U techvocab_user -d techvocab

# Xem tables đã được tạo tự động bởi init_db()
\dt
```

Kết quả mong đợi:

```
            List of relations
 Schema |        Name        | Type  |     Owner
--------+--------------------+-------+----------------
 public | articles           | table | techvocab_user
 public | user_word_progress | table | techvocab_user
 public | users              | table | techvocab_user
 public | words              | table | techvocab_user
(4 rows)
```

```bash
# Thoát psql
\q
```

> Tables được tạo tự động bởi `init_db()` trong `lifespan` của `main.py`.
> SQLAlchemy đọc tất cả models đã import → dịch thành `CREATE TABLE IF NOT EXISTS`.
> Không cần viết SQL thủ công.

---

## Cách 2 — Cài PostgreSQL trực tiếp trên Windows

> Dùng khi muốn chạy local mà không cần Docker.

### Bước 1 — Tải và cài PostgreSQL

1. Vào https://www.postgresql.org/download/windows/
2. Tải **PostgreSQL 16** (hoặc mới nhất)
3. Chạy installer → Next → Next → đặt **password cho user `postgres`** (nhớ password này!)
4. Port mặc định: **5432** — giữ nguyên
5. Cài xong → PostgreSQL chạy tự động như Windows service

### Bước 2 — Tạo database và user cho TechVocab

Mở **SQL Shell (psql)** từ Start Menu. Nhập password `postgres` khi được hỏi.

```sql
-- Tạo user riêng (không dùng superuser postgres trong app)
CREATE USER techvocab_user WITH PASSWORD 'techvocab_pass';

-- Tạo database và gán owner
CREATE DATABASE techvocab OWNER techvocab_user;

-- Cấp quyền
GRANT ALL PRIVILEGES ON DATABASE techvocab TO techvocab_user;

-- Thoát
\q
```

### Bước 3 — Kiểm tra kết nối bằng psql

```powershell
# Kết nối bằng user mới tạo
psql -U techvocab_user -d techvocab -h localhost

# Nếu thấy prompt: techvocab=#
# → kết nối thành công

# Thoát
\q
```

### Bước 4 — Cài asyncpg vào venv

```powershell
cd e:\MY_ASSETS\Work\build_base\techvocab\backend
.venv\Scripts\activate
pip install asyncpg==0.30.0
```

### Bước 5 — Cập nhật file .env

```env
# Comment dòng SQLite
# DATABASE_URL=sqlite+aiosqlite:///./techvocab.db

# PostgreSQL local — dùng localhost thay vì db
DATABASE_URL=postgresql+asyncpg://techvocab_user:techvocab_pass@localhost:5432/techvocab
```

> Khác với Docker: local dùng `localhost`, Docker dùng tên service `db`.

### Bước 6 — Chạy backend

```powershell
uvicorn app.main:app --reload
```

Kết quả thành công — backend in ra SQL khi tạo tables (vì `DEBUG=true`):

```
INFO:     Application startup complete.
2024-...-... CREATE TABLE IF NOT EXISTS users (...)
2024-...-... CREATE TABLE IF NOT EXISTS words (...)
2024-...-... CREATE TABLE IF NOT EXISTS articles (...)
2024-...-... CREATE TABLE IF NOT EXISTS user_word_progress (...)
INFO:     Uvicorn running on http://127.0.0.1:8000
```

### Bước 7 — Verify tables được tạo

```powershell
psql -U techvocab_user -d techvocab -h localhost -c "\dt"
```

---

## Kiểm tra app hoạt động đúng sau khi đổi DB

### Test nhanh qua Swagger UI

1. Mở http://localhost:8000/docs
2. Thử **POST /api/auth/register** — đăng ký tài khoản mới
3. Thử **POST /api/auth/login** — đăng nhập → nhận access_token
4. Click **Authorize** (nút khóa) → dán token vào
5. Thử **GET /api/words** → nhận `[]` (list rỗng, nhưng không lỗi = kết nối DB OK)

### Xem data trong PostgreSQL

```sql
-- Kết nối vào DB
psql -U techvocab_user -d techvocab -h localhost

-- Xem user vừa đăng ký
SELECT id, email, username, created_at FROM users;

-- Xem từ vựng
SELECT id, term, category FROM words LIMIT 5;

-- Thoát
\q
```

---

## Lỗi thường gặp

### `connection refused` hoặc `could not connect to server`

```
sqlalchemy.exc.OperationalError: connection to server at "localhost" failed: 
Connection refused
```

**Nguyên nhân:** PostgreSQL server chưa chạy.

```powershell
# Windows — kiểm tra service
Get-Service postgresql*

# Nếu Status = Stopped → start lại
Start-Service postgresql-x64-16
```

---

### `password authentication failed`

```
FATAL: password authentication failed for user "techvocab_user"
```

**Nguyên nhân:** Sai password trong DATABASE_URL.

```sql
-- Đổi lại password trong psql (đăng nhập bằng postgres trước)
ALTER USER techvocab_user WITH PASSWORD 'techvocab_pass';
```

---

### `database "techvocab" does not exist`

```powershell
# Tạo lại database
psql -U postgres -c "CREATE DATABASE techvocab OWNER techvocab_user;"
```

---

### Docker: `backend exited` ngay lập tức

```powershell
# Xem log chi tiết của backend
docker-compose logs backend

# Thường là do .env chưa đổi sang PostgreSQL URL
# Kiểm tra DATABASE_URL trong backend/.env
```

---

### Docker: muốn reset hoàn toàn (xoá data)

```powershell
# Dừng + xoá containers VÀ volumes (mất hết data trong DB)
docker-compose down -v

# Chạy lại từ đầu
docker-compose up --build
```

---

## So sánh URL kết nối

| Môi trường | DATABASE_URL |
|---|---|
| Local SQLite | `sqlite+aiosqlite:///./techvocab.db` |
| Local PostgreSQL | `postgresql+asyncpg://techvocab_user:techvocab_pass@localhost:5432/techvocab` |
| Docker PostgreSQL | `postgresql+asyncpg://techvocab_user:techvocab_pass@db:5432/techvocab` |

> Sự khác nhau duy nhất giữa Local và Docker: `localhost` vs `db`.
> `db` = tên service trong `docker-compose.yml`, Docker tự resolve thành IP của container.
