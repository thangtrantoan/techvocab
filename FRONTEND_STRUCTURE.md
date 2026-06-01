# Khung Frontend — TechVocab

> Đọc file này để hiểu toàn bộ frontend Next.js được ghép lại như thế nào.
> So sánh với BACKEND_STRUCTURE.md để thấy FE và BE kết nối ra sao.

---

## Sơ đồ tổng quan

```
Browser (người dùng)
        │
        │  click, nhập, submit
        ▼
┌─────────────────────────────────────────────────┐
│               App Router (Next.js)               │
│         src/app/ — mỗi folder = 1 route          │
│                                                  │
│  /          → app/page.tsx        (Home)          │
│  /login     → app/(auth)/login/   (Login)         │
│  /vocab     → app/vocab/          (Vocab list)    │
│  /vocab/quiz→ app/vocab/quiz/     (Flashcard)     │
│  /articles  → app/articles/       (Article list)  │
│  /articles/3→ app/articles/[id]/  (Article detail)│
│  /progress  → app/progress/       (Dashboard)     │
└──────────────────────────────────────────────────┘
        │
        │ bao bởi layout.tsx (Navbar + Providers)
        │
        ▼
┌────────────────────────────────────────────────┐
│              components/ui/                    │
│                                               │
│  Navbar.tsx    → thanh nav trên cùng          │
│  Providers.tsx → QueryClient context          │
└────────────────────────────────────────────────┘
        │
        │ gọi API khi cần data
        ▼
┌────────────────────────────────────────────────┐
│                  lib/api.ts                    │
│                                               │
│  authApi   → /api/auth/...                    │
│  wordsApi  → /api/words/...                   │
│  articlesApi → /api/articles/...              │
│  quizApi   → /api/quiz/...                    │
│  claudeApi → /api/claude/...                  │
└────────────────────────────────────────────────┘
        │
        │ HTTP request
        ▼
   FastAPI Backend (localhost:8000)
```

---

## Khái niệm quan trọng nhất: Server vs Client Component

> Đây là điểm khác biệt lớn nhất của Next.js so với React thuần.

```
Server Component (mặc định, không có "use client")
├── Render HTML ở server → gửi về browser
├── Nhanh hơn, tốt cho SEO
├── KHÔNG dùng được: useState, useEffect, onClick, localStorage
└── Ví dụ: layout.tsx, page.tsx (khi không cần interactivity)

Client Component ("use client" ở dòng đầu)
├── Chạy ở browser sau khi tải về
├── Dùng được: useState, useEffect, event handlers, browser APIs
└── Ví dụ: VocabPage, QuizPage, Navbar (cần state và events)
```

Trong project này: **mọi page đều là Client Component** vì cần gọi API và xử lý state.

---

## 5 Layer Frontend

### 1. `app/layout.tsx` — Khung bao toàn bộ app
```
app/
└── layout.tsx
```
- Render 1 lần, bao mọi page
- Chứa: `<html>`, `<body>`, `<Navbar>`, `<Providers>`
- Thêm gì ở đây → xuất hiện trên tất cả trang
- Export `metadata` → Next.js tự inject `<title>` và `<meta>` vào `<head>`

```
layout.tsx
  └── Providers (QueryClient context)
        └── Navbar
        └── <main>
              └── {children} ← nội dung từng page thay vào đây
```

---

### 2. `app/` — Pages (App Router)
```
app/
├── page.tsx              → route "/"
├── (auth)/
│   ├── login/page.tsx    → route "/login"
│   └── register/page.tsx → route "/register"
├── vocab/
│   ├── page.tsx          → route "/vocab"
│   └── quiz/page.tsx     → route "/vocab/quiz"
├── articles/
│   ├── page.tsx          → route "/articles"
│   └── [id]/page.tsx     → route "/articles/1", "/articles/2"...
└── progress/
    └── page.tsx          → route "/progress"
```

**Quy tắc App Router:**
- Mỗi `page.tsx` = 1 route
- Tên folder = đoạn URL tương ứng
- `[id]` = dynamic segment — nhận bất kỳ giá trị nào
- `(auth)` = route group — nhóm logic, KHÔNG xuất hiện trong URL

---

### 3. `components/ui/` — Shared Components
```
components/ui/
├── Providers.tsx  → bọc TanStack Query context
└── Navbar.tsx     → thanh điều hướng
```
- Component dùng chung cho nhiều page
- Đặt ở đây thay vì trong từng page để tránh lặp code
- Nếu muốn thêm component dùng nhiều nơi → tạo file mới ở đây

---

### 4. `lib/api.ts` — API Layer
```
lib/
└── api.ts
```
- **1 chỗ duy nhất** chứa tất cả HTTP calls đến backend
- Axios instance với baseURL và auto-attach token
- Group theo tính năng: `authApi`, `wordsApi`, `articlesApi`, `quizApi`, `claudeApi`

```
Component muốn data → import từ lib/api.ts → gọi hàm → nhận data
Component KHÔNG bao giờ gọi fetch()/axios() trực tiếp
```

**Tại sao tách ra?**
- Đổi URL backend → chỉ sửa `.env`, không đụng component
- Dễ mock khi test
- Không lặp URL string ở nhiều file

---

### 5. `lib/utils.ts` + `types/index.ts` — Helpers & Types
```
lib/
└── utils.ts      → cn(), difficultyLabel()

types/
└── index.ts      → TypeScript interfaces: User, Word, Article...
```

**utils.ts:**
- `cn()` — gộp Tailwind classes an toàn (tránh conflict)
- `difficultyLabel()` — convert số → text ("Easy", "Medium", "Hard")

**types/index.ts:**
- Định nghĩa shape của data từ backend
- Mọi component dùng chung, không tự định nghĩa type riêng
- Phải sync với Python schemas của backend

---

## Data Flow — Từ click đến UI update

### Ví dụ: User thêm từ mới trên VocabPage

```
1. User nhập form, click "Add Word"
      ↓
2. onSubmit chạy → createWord.mutate()
      ↓
3. useMutation gọi wordsApi.create(form)
      ↓
4. lib/api.ts: axios.post("/api/words", data)
   interceptor tự gắn Authorization header
      ↓
5. FastAPI backend nhận request, lưu DB, trả JSON
      ↓
6. onSuccess callback chạy:
   - qc.invalidateQueries(["words"]) → đánh dấu cache cũ
   - Reset form về trống
      ↓
7. TanStack Query tự refetch GET /api/words
      ↓
8. words state cập nhật → React re-render
      ↓
9. Từ mới xuất hiện trong list — không cần reload trang
```

---

## TanStack Query — Hiểu 3 khái niệm cốt lõi

### useQuery — đọc data
```typescript
const { data, isLoading } = useQuery({
  queryKey: ["words"],           // cache key — unique identifier
  queryFn: () => wordsApi.list() // hàm fetch data
});
```
- Tự cache — lần 2 vào trang: lấy từ cache, không fetch lại
- Tự xử lý loading/error state
- `queryKey` giống nhau ở nhiều component → share cùng 1 cache

### useMutation — thay đổi data
```typescript
const mutation = useMutation({
  mutationFn: (data) => wordsApi.create(data),  // hàm gọi API
  onSuccess: () => { /* chạy sau khi thành công */ }
});
mutation.mutate(formData); // trigger
```
- Dùng cho POST, PUT, DELETE
- `onSuccess` → nơi invalidate cache để trigger refetch

### invalidateQueries — "làm cũ" cache
```typescript
qc.invalidateQueries({ queryKey: ["words"] });
```
- Báo TanStack Query: cache ["words"] đã lỗi thời
- Tự động refetch lại → UI cập nhật
- **Không cần tự manage state của list** — Query tự lo

---

## Luồng Login → Truy cập Protected Page

```
1. User điền email/password → POST /api/auth/login
      ↓
2. Backend trả { access_token: "eyJ..." }
      ↓
3. localStorage.setItem("access_token", token)
      ↓
4. router.push("/") → chuyển về Home
      ↓
5. User vào /vocab → VocabPage gọi wordsApi.list()
      ↓
6. interceptors.request.use đọc token từ localStorage
   → gắn: Authorization: Bearer eyJ...
      ↓
7. Backend verify token → trả data
```

**Vấn đề hiện tại:**
Không có middleware bảo vệ route — user chưa đăng nhập vẫn vào được `/vocab`.
API sẽ trả 401 (không có token) nhưng UI không redirect về login.
→ **Phase 2**: thêm Next.js middleware.js để check token và redirect.

---

## Tailwind CSS — Cách đọc class names

Tailwind dùng class names có quy tắc: `property-value`

```
text-gray-500    → color: gray, shade 500
bg-primary-600   → background: primary color, shade 600
px-4             → padding-left + padding-right: 1rem (16px)
py-2             → padding-top + padding-bottom: 0.5rem (8px)
rounded-xl       → border-radius lớn
border           → border 1px solid
hover:shadow-md  → shadow khi hover
sm:grid-cols-2   → 2 columns khi màn hình >= sm (640px)
disabled:opacity-50 → opacity 50% khi element bị disabled
```

Không cần nhớ hết — VS Code extension **Tailwind CSS IntelliSense** gợi ý khi gõ.

---

## Thêm tính năng mới — làm theo thứ tự này

**Ví dụ: thêm trang "Ghi chú" (Notes)**

```
Bước 1: types/index.ts
        → thêm interface Note { id, content, word_id }

Bước 2: lib/api.ts
        → thêm notesApi = { list, create, delete }

Bước 3: app/notes/page.tsx
        → tạo page mới với useQuery + useMutation

Bước 4: components/ui/Navbar.tsx
        → thêm { href: "/notes", label: "Notes" } vào NAV_LINKS
```

Không cần đụng vào: `layout.tsx`, `Providers.tsx`, `utils.ts`

---

## Files config không phải TypeScript

| File | Vai trò |
|---|---|
| `package.json` | Danh sách thư viện, scripts: dev/build/start |
| `tsconfig.json` | Cấu hình TypeScript, alias `@/*` → `src/*` |
| `next.config.ts` | Cấu hình Next.js |
| `tailwind.config.ts` | Màu sắc custom, content paths |
| `postcss.config.js` | Pipeline xử lý CSS (Tailwind cần PostCSS) |
| `.env.local` | Biến môi trường: `NEXT_PUBLIC_API_URL` |

**NEXT_PUBLIC_ prefix:**
Biến môi trường Next.js mặc định chỉ có ở server.
Thêm `NEXT_PUBLIC_` → expose sang browser (client).
`NEXT_PUBLIC_API_URL` cần ở client vì browser gọi API trực tiếp.
