# DevOps Learning Roadmap — TechVocab

> Học DevOps qua chính project này — không học lý thuyết chay.
> Mỗi topic đều có lệnh thực tế để chạy ngay trên TechVocab.

---

## DevOps là gì?

```
Developer viết code → DevOps đưa code lên server → User dùng được

Không có DevOps:
  Dev: "Code chạy trên máy tôi rồi!"
  Server: crashes

Có DevOps:
  Code → Test tự động → Build → Deploy → Monitor → Alert khi lỗi
```

DevOps = **Development + Operations** — cầu nối giữa viết code và vận hành hệ thống.

---

## Bức tranh lớn — CI/CD Pipeline

```
Developer push code lên GitHub
        │
        ▼
┌─────────────────┐
│   CI (Test)     │  ← Tự động chạy tests, kiểm tra code
│                 │     Nếu fail → báo ngay, không deploy
└────────┬────────┘
         │ pass
         ▼
┌─────────────────┐
│   CD (Build)    │  ← Tự động build Docker image
│                 │     Đóng gói app thành 1 "hộp" hoàn chỉnh
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   CD (Deploy)   │  ← Đưa image lên server production
│                 │     User có thể dùng version mới
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   Monitor       │  ← Theo dõi app có đang chạy không
│                 │     Alert khi có lỗi hoặc chậm
└─────────────────┘
```

---

## Level 0 — Linux Command Line Cơ Bản

> DevOps làm việc chủ yếu trên Linux terminal. Phải thạo những lệnh này.

- [ ] **Di chuyển và xem file**
  ```bash
  pwd               # đang ở đâu?
  ls -la            # xem tất cả file (kể cả ẩn)
  cd /path/to/dir   # di chuyển vào thư mục
  cat file.txt      # xem nội dung file
  tail -f app.log   # xem log realtime (theo dõi file đang được ghi)
  ```

- [ ] **Quản lý process**
  ```bash
  ps aux            # xem tất cả process đang chạy
  kill -9 PID       # force kill 1 process
  top / htop        # xem CPU, RAM usage realtime
  ```

- [ ] **Network**
  ```bash
  curl http://localhost:8000/health   # gọi HTTP request từ terminal
  netstat -tulnp    # xem port nào đang được dùng
  ping google.com   # kiểm tra kết nối mạng
  ```

- [ ] **File permissions**
  ```bash
  chmod +x script.sh   # cho phép chạy file như executable
  chown user:group file # đổi owner của file
  ```

- [ ] **Environment variables**
  ```bash
  export MY_VAR=hello   # set biến môi trường
  echo $MY_VAR          # đọc biến
  env                   # xem tất cả biến hiện tại
  ```

---

## Level 1 — Docker Cơ Bản

> Đây là công cụ quan trọng nhất của DevOps hiện đại.
> File thực hành: `backend/Dockerfile`, `frontend/Dockerfile`, `docker-compose.yml`

### Docker là gì?

```
Không có Docker:
  "Chạy được trên máy tôi nhưng không chạy được trên server"
  → Vì máy dev và server có môi trường khác nhau

Có Docker:
  App + dependencies + config đóng gói vào 1 container
  → Container chạy giống nhau mọi nơi
```

### Khái niệm cốt lõi

- [ ] **Image vs Container**
  ```
  Image  = "bản thiết kế" — file tĩnh, như ISO của Windows
  Container = Image đang chạy — như Windows đã cài lên máy

  1 Image → chạy được nhiều Container
  ```

- [ ] **Dockerfile — hướng dẫn build image**
  ```dockerfile
  FROM python:3.12-slim    # bắt đầu từ image có sẵn (base image)
  WORKDIR /app             # thư mục làm việc trong container
  COPY requirements.txt .  # copy file vào container
  RUN pip install -r requirements.txt  # chạy lệnh khi build
  COPY . .                 # copy toàn bộ code
  CMD ["uvicorn", "app.main:app"]  # lệnh chạy khi container start
  ```
  Xem file thực tế: `backend/Dockerfile`

- [ ] **Các lệnh Docker cơ bản**
  ```bash
  # Build image từ Dockerfile trong thư mục hiện tại
  docker build -t techvocab-backend .

  # Chạy container từ image
  docker run -p 8000:8000 techvocab-backend
  # -p 8000:8000 = map port 8000 của container ra port 8000 của máy host

  # Xem container đang chạy
  docker ps

  # Xem logs của container
  docker logs <container_id>
  docker logs -f <container_id>   # -f = follow (realtime)

  # Vào bên trong container (như SSH)
  docker exec -it <container_id> bash

  # Dừng container
  docker stop <container_id>

  # Xoá container đã dừng
  docker rm <container_id>

  # Xem tất cả images
  docker images

  # Xoá image
  docker rmi <image_name>
  ```

- [ ] **Layer caching — tại sao thứ tự trong Dockerfile quan trọng**
  ```dockerfile
  # TỆ — copy code trước khi install → mỗi lần sửa code phải install lại
  COPY . .
  RUN pip install -r requirements.txt

  # TỐT — install trước, copy code sau → dùng cache nếu requirements không đổi
  COPY requirements.txt .
  RUN pip install -r requirements.txt
  COPY . .
  ```
  Thực hành: sửa 1 dòng code trong `app/main.py`, build lại → thấy layer install được cache.

---

## Level 2 — Docker Compose

> Chạy nhiều container cùng lúc và để chúng nói chuyện với nhau.
> File thực hành: `docker-compose.yml`

- [ ] **docker-compose.yml là gì?**
  ```yaml
  services:
    backend:           # tên service (hostname trong network nội bộ)
      build: ./backend # build từ Dockerfile nằm ở đâu
      ports:
        - "8000:8000"  # host:container
      env_file:
        - ./backend/.env
      depends_on:
        - db           # chờ db start trước

    frontend:
      build: ./frontend
      ports:
        - "3000:3000"
  ```

- [ ] **Các lệnh docker-compose**
  ```bash
  docker-compose up --build     # build và chạy tất cả services
  docker-compose up -d          # chạy ở background (detached)
  docker-compose down           # dừng và xoá containers
  docker-compose down -v        # xoá cả volumes (reset database)
  docker-compose logs -f        # xem logs tất cả services
  docker-compose logs -f backend # xem logs 1 service cụ thể
  docker-compose ps             # xem trạng thái các services
  docker-compose restart backend # restart 1 service
  docker-compose exec backend bash # vào bên trong container backend
  ```

- [ ] **Volumes — giữ data khi container restart**
  ```yaml
  services:
    backend:
      volumes:
        - ./backend:/app          # sync code từ máy vào container (dev)
        - db_data:/app/data       # volume lưu database (persist)

  volumes:
    db_data:  # khai báo named volume
  ```
  Không có volume → restart container → mất hết database.

- [ ] **Thực hành với TechVocab**
  ```bash
  # Chạy app
  docker-compose up --build

  # Xem app đang chạy
  docker-compose ps

  # Vào container backend, chạy lệnh Python
  docker-compose exec backend python -c "from app.config import settings; print(settings.app_name)"

  # Xem database bên trong container
  docker-compose exec backend ls -la *.db

  # Reset hoàn toàn
  docker-compose down -v && docker-compose up --build
  ```

---

## Level 3 — Environment & Configuration

> Quản lý config khác nhau cho dev, staging, production.
> File thực hành: `backend/.env.example`, `frontend/.env.example`

- [ ] **Tại sao cần .env?**
  ```
  Database URL:  dev=sqlite, production=postgresql
  API Keys:      không được commit lên git
  Debug mode:    dev=true, production=false
  Secret key:    mỗi môi trường khác nhau
  ```

- [ ] **Các môi trường thường gặp**
  ```
  Development  → máy local của dev, debug=true, SQLite
  Staging      → server giống production để test, dùng data giả
  Production   → server thật, user thật đang dùng
  ```

- [ ] **12-Factor App — nguyên tắc vàng**
  - Config đọc từ environment variables, không hardcode
  - Logs ghi ra stdout (không ghi file)
  - Stateless — không lưu state trong memory giữa requests
  - `backend/app/config.py` tuân theo nguyên tắc này

- [ ] **Secret management**
  ```bash
  # KHÔNG BAO GIỜ làm thế này
  ANTHROPIC_API_KEY=sk-ant-123 git commit -m "add key"

  # Kiểm tra .gitignore đã có .env chưa
  cat .gitignore | grep env

  # Nếu lỡ commit secret → rotate key ngay lập tức
  # Coi như key đó đã bị lộ dù chưa ai thấy
  ```

---

## Level 4 — CI/CD với GitHub Actions

> Tự động test và deploy mỗi khi push code.

- [ ] **GitHub Actions là gì?**
  ```
  Push code lên GitHub
      → GitHub tự chạy workflow (file .yml trong .github/workflows/)
      → Workflow: install → test → build → deploy
      → Kết quả: ✅ Pass hoặc ❌ Fail
  ```

- [ ] **Tạo workflow cho TechVocab**

  Tạo file `.github/workflows/ci.yml`:
  ```yaml
  name: CI

  on:
    push:
      branches: [main]
    pull_request:
      branches: [main]

  jobs:
    test-backend:
      runs-on: ubuntu-latest

      steps:
        - uses: actions/checkout@v4

        - name: Set up Python
          uses: actions/setup-python@v5
          with:
            python-version: "3.12"

        - name: Install dependencies
          run: |
            cd backend
            pip install -r requirements.txt

        - name: Run tests
          run: |
            cd backend
            pytest tests/ -v
          env:
            ANTHROPIC_API_KEY: "dummy-for-tests"
            SECRET_KEY: "test-secret-key"
            DATABASE_URL: "sqlite+aiosqlite:///./test.db"
  ```

- [ ] **Secrets trong GitHub Actions**
  ```
  GitHub repo → Settings → Secrets and variables → Actions
  → New repository secret → ANTHROPIC_API_KEY = sk-ant-...

  Trong workflow dùng: ${{ secrets.ANTHROPIC_API_KEY }}
  ```

- [ ] **Xem kết quả CI**
  ```
  GitHub repo → tab Actions → xem từng workflow run
  Click vào run → xem từng step → xem log chi tiết khi fail
  ```

---

## Level 5 — Web Server & Reverse Proxy

> Nginx đứng trước app, nhận request từ internet và chuyển vào đúng service.

- [ ] **Nginx là gì?**
  ```
  Internet → Nginx (port 80/443) → Backend (port 8000)
                                 → Frontend (port 3000)

  Nginx làm:
  - SSL termination (HTTPS)
  - Load balancing
  - Static file serving
  - Rate limiting
  - Gzip compression
  ```

- [ ] **Nginx config cơ bản cho TechVocab**
  ```nginx
  server {
      listen 80;
      server_name yourdomain.com;

      # Frontend
      location / {
          proxy_pass http://localhost:3000;
      }

      # Backend API
      location /api/ {
          proxy_pass http://localhost:8000;
          proxy_set_header Host $host;
          proxy_set_header X-Real-IP $remote_addr;
      }
  }
  ```

- [ ] **HTTPS với Let's Encrypt (free SSL)**
  ```bash
  apt install certbot python3-certbot-nginx
  certbot --nginx -d yourdomain.com
  # Certbot tự sửa nginx config, tự renew cert
  ```

---

## Level 6 — Deploy lên Cloud

> Đưa TechVocab từ máy local lên internet.

### Lựa chọn phổ biến cho project học

| Platform | Chi phí | Phù hợp |
|---|---|---|
| **Railway** | Free tier có | Dễ nhất — push code là deploy |
| **Render** | Free tier có | Tương tự Railway |
| **VPS (DigitalOcean/Vultr)** | ~$6/tháng | Học được nhiều nhất |
| AWS/GCP/Azure | Phức tạp + tốn tiền | Production thật sự |

### Deploy lên VPS (học nhiều nhất)

```bash
# 1. SSH vào server
ssh root@your-server-ip

# 2. Cài Docker
curl -fsSL https://get.docker.com | sh

# 3. Clone code
git clone https://github.com/yourname/techvocab.git
cd techvocab

# 4. Tạo .env files
cp backend/.env.example backend/.env
# Điền secrets...

# 5. Chạy
docker-compose up -d

# 6. Xem logs
docker-compose logs -f
```

- [ ] **Thực hành: Deploy TechVocab lên Railway**
  ```
  1. Tạo account Railway.app
  2. New Project → Deploy from GitHub repo
  3. Add biến môi trường (ANTHROPIC_API_KEY, SECRET_KEY...)
  4. Railway tự build và deploy
  5. Nhận URL public: https://techvocab-xxx.railway.app
  ```

---

## Level 7 — Monitoring & Logging

> App chạy rồi nhưng làm sao biết nó có đang chạy tốt không?

- [ ] **Health check**
  ```bash
  # TechVocab đã có sẵn endpoint này
  curl https://yourdomain.com/health
  # → {"status": "ok"}

  # Nếu không trả về 200 → có vấn đề
  ```

- [ ] **Xem logs**
  ```bash
  # Docker logs
  docker-compose logs -f backend

  # Lọc logs theo thời gian
  docker-compose logs --since 1h backend

  # Grep lỗi
  docker-compose logs backend | grep ERROR
  ```

- [ ] **Uptime monitoring (free)**
  ```
  UptimeRobot.com → Monitor → HTTP → nhập URL health check
  → Ping mỗi 5 phút → Alert email khi down
  ```

- [ ] **Structured logging — logs dễ đọc hơn**
  ```python
  # Thay vì: print("User login failed")
  # Dùng:
  import logging
  logger = logging.getLogger(__name__)
  logger.error("Login failed", extra={"email": email, "ip": request.client.host})
  ```

---

## Level 8 — Database trong Production

> SQLite chỉ dùng cho dev. Production cần PostgreSQL.

- [ ] **Tại sao không dùng SQLite cho production?**
  ```
  SQLite:
  - File .db nằm trong container → mất khi container restart
  - Không hỗ trợ concurrent writes tốt
  - Không scale được

  PostgreSQL:
  - Chạy riêng biệt (container hoặc managed service)
  - Data persist ngoài container
  - Scale tốt, hỗ trợ nhiều kết nối đồng thời
  ```

- [ ] **Đổi TechVocab sang PostgreSQL**

  Thêm vào `docker-compose.yml`:
  ```yaml
  services:
    db:
      image: postgres:16-alpine
      environment:
        POSTGRES_DB: techvocab
        POSTGRES_USER: user
        POSTGRES_PASSWORD: password
      volumes:
        - postgres_data:/var/lib/postgresql/data
      healthcheck:
        test: ["CMD-SHELL", "pg_isready -U user"]
        interval: 5s

    backend:
      depends_on:
        db:
          condition: service_healthy

  volumes:
    postgres_data:
  ```

  Đổi `DATABASE_URL` trong `.env`:
  ```env
  DATABASE_URL=postgresql+asyncpg://user:password@db:5432/techvocab
  ```

  Thêm vào `requirements.txt`:
  ```
  asyncpg==0.30.0
  ```

- [ ] **Database migrations với Alembic**
  ```bash
  # Khởi tạo Alembic (1 lần duy nhất)
  alembic init migrations

  # Tạo migration file khi thay đổi model
  alembic revision --autogenerate -m "add notes field to word"

  # Chạy migration (apply thay đổi vào DB)
  alembic upgrade head

  # Rollback 1 bước
  alembic downgrade -1
  ```

---

## Học path gợi ý

```
Tuần 1: Level 0 + 1
         → Thạo Linux command line
         → Hiểu Dockerfile, build image TechVocab thủ công
         → docker run backend, xem logs

Tuần 2: Level 2
         → docker-compose up --build TechVocab
         → Thêm PostgreSQL vào docker-compose.yml
         → Thực hành: down -v, up --build, xem data persist không

Tuần 3: Level 3 + 4
         → Tạo GitHub repo, push TechVocab lên
         → Tạo .github/workflows/ci.yml
         → Push code → xem CI chạy tự động trên GitHub Actions

Tuần 4: Level 6
         → Thuê VPS $6/tháng (DigitalOcean, Vultr)
         → SSH vào, cài Docker, deploy TechVocab
         → Cấu hình Nginx + HTTPS

Tuần 5+: Level 5, 7, 8
         → Monitoring với UptimeRobot
         → Alembic migrations
         → Tìm hiểu thêm: Kubernetes, Terraform
```

---

## Checklist DevOps cho TechVocab

Đánh dấu khi hoàn thành:

- [ ] Build Docker image backend thành công
- [ ] Build Docker image frontend thành công
- [ ] `docker-compose up` chạy được cả 2 service
- [ ] Đổi SQLite sang PostgreSQL trong docker-compose
- [ ] Push code lên GitHub
- [ ] CI tự chạy tests khi push
- [ ] Deploy lên VPS hoặc Railway
- [ ] HTTPS hoạt động
- [ ] Health check endpoint trả về 200
- [ ] UptimeRobot monitoring bật
- [ ] Alembic migration thay cho init_db()

---

## Thuật ngữ DevOps hay gặp

| Thuật ngữ | Nghĩa đơn giản |
|---|---|
| **CI** (Continuous Integration) | Tự động test mỗi khi push code |
| **CD** (Continuous Delivery/Deploy) | Tự động deploy sau khi test pass |
| **Container** | "Hộp" chứa app + dependencies, chạy được mọi nơi |
| **Image** | Bản thiết kế của container |
| **Registry** | Kho lưu trữ Docker images (Docker Hub, GHCR) |
| **Orchestration** | Quản lý nhiều container (Kubernetes, Docker Swarm) |
| **Load balancer** | Phân chia traffic đến nhiều server |
| **Reverse proxy** | Nginx đứng trước app, nhận request và chuyển tiếp |
| **SSL/TLS** | Mã hoá HTTPS |
| **VPS** | Virtual Private Server — máy chủ ảo thuê theo tháng |
| **IaC** | Infrastructure as Code — cấu hình server bằng code |
| **Zero downtime deploy** | Deploy version mới mà user không bị gián đoạn |
