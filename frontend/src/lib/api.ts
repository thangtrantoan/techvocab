import axios from "axios";

// ─────────────────────────────────────────────
// api (axios instance)
// ─────────────────────────────────────────────
// Nó là gì?
//   Axios instance được cấu hình sẵn: có baseURL, tự gắn token.
//   Thay vì gọi axios.get("http://localhost:8000/api/words") mỗi lần,
//   chỉ cần api.get("/api/words") — ngắn hơn, không lặp URL.
//
// Tại sao có nó?
//   1 chỗ cấu hình, dùng được mọi nơi. Nếu đổi URL backend → chỉ sửa .env.
//   ?? "http://localhost:8000" → fallback nếu biến môi trường chưa set.
//
// Có thể thay thế không?
//   Có thể dùng fetch() thuần nhưng phải tự xử lý header, error, JSON parse.
//   Axios làm hết những việc đó. Có thể thay bằng ky hoặc ofetch nếu muốn nhẹ hơn.
// ─────────────────────────────────────────────
const api = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000",
});

// ─────────────────────────────────────────────
// interceptors.request.use
// ─────────────────────────────────────────────
// Nó là gì?
//   Interceptor = "bộ lọc" chặn MỌI request TRƯỚC khi gửi đi.
//   Tự động đọc token từ localStorage → gắn vào header Authorization.
//
// Tại sao có nó?
//   Không cần thêm header thủ công trong từng API call.
//   Tất cả request tự mang token → backend nhận ra user là ai.
//
// typeof window !== "undefined":
//   Next.js render cả server lẫn client. Server không có localStorage
//   → kiểm tra trước để tránh crash khi render phía server.
//
// Có thể bỏ không?
//   Không nên. Bỏ đi thì mọi protected endpoint sẽ trả 401
//   vì không có token trong header.
// ─────────────────────────────────────────────
api.interceptors.request.use((config) => {
  if (typeof window !== "undefined") {
    const token = localStorage.getItem("access_token");
    if (token) config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// ─────────────────────────────────────────────
// authApi
// ─────────────────────────────────────────────
// Nó là gì?
//   Object nhóm tất cả API calls liên quan đến auth.
//   register → POST /api/auth/register
//   login    → POST /api/auth/login → nhận { access_token }
//
// Tại sao có nó?
//   Gom API calls theo nhóm tính năng → import rõ ràng: authApi.login(...)
//   Thay vì nhớ URL cụ thể ở mỗi component.
//
// Có thể bỏ không?
//   Có thể gọi api.post() trực tiếp trong component nhưng sẽ lặp URL,
//   khó maintain khi backend đổi endpoint.
// ─────────────────────────────────────────────
export const authApi = {
  register: (data: { email: string; username: string; password: string }) =>
    api.post("/api/auth/register", data),
  login: (data: { email: string; password: string }) =>
    api.post<{ access_token: string; token_type: string }>("/api/auth/login", data),
};

// ─────────────────────────────────────────────
// wordsApi
// ─────────────────────────────────────────────
// Nó là gì?
//   Nhóm API calls cho từ vựng: list, create, get 1 từ, delete.
//   list(category?) → có thể lọc theo category hoặc lấy hết.
//
// Tại sao có nó?
//   Tách API layer khỏi UI layer — component không cần biết URL cụ thể.
//   Dễ mock khi viết test.
// ─────────────────────────────────────────────
export const wordsApi = {
  list: (category?: string) =>
    api.get("/api/words", { params: category ? { category } : undefined }),
  create: (data: { term: string; definition: string; example_sentence?: string; category?: string; difficulty?: number }) =>
    api.post("/api/words", data),
  get: (id: number) => api.get(`/api/words/${id}`),
  delete: (id: number) => api.delete(`/api/words/${id}`),
};

// ─────────────────────────────────────────────
// articlesApi
// ─────────────────────────────────────────────
// Nó là gì?
//   Nhóm API calls cho bài đọc: list, get 1 bài, create.
//
// Tại sao có nó?
//   Tương tự wordsApi — tách API calls ra 1 chỗ để dễ quản lý.
// ─────────────────────────────────────────────
export const articlesApi = {
  list: (category?: string) =>
    api.get("/api/articles", { params: category ? { category } : undefined }),
  get: (id: number) => api.get(`/api/articles/${id}`),
  create: (data: { title: string; content: string; source_url?: string; category?: string; difficulty?: number }) =>
    api.post("/api/articles", data),
};

// ─────────────────────────────────────────────
// quizApi
// ─────────────────────────────────────────────
// Nó là gì?
//   getDueWords → lấy danh sách từ cần ôn hôm nay
//   submit      → nộp kết quả quality sau khi ôn 1 từ → backend update SM-2
// ─────────────────────────────────────────────
export const quizApi = {
  getDueWords: () => api.get("/api/quiz/due"),
  submit: (data: { word_id: number; quality: number }) =>
    api.post("/api/quiz/submit", data),
};

// ─────────────────────────────────────────────
// claudeApi
// ─────────────────────────────────────────────
// Nó là gì?
//   Nhóm API calls đến Claude AI endpoints trên backend.
//   generateArticleQuiz → tạo câu hỏi comprehension từ bài đọc
//   explainWord         → giải thích từ trong ngữ cảnh câu cụ thể
//   getExampleSentence  → tạo câu ví dụ cho từ vựng
//
// Lưu ý:
//   Các call này chậm hơn (2-5s) vì backend phải gọi Claude API.
//   Component cần xử lý loading state cho UX tốt.
// ─────────────────────────────────────────────
export const claudeApi = {
  generateArticleQuiz: (articleId: number, numQuestions = 5) =>
    api.post(`/api/claude/article/${articleId}/quiz`, null, {
      params: { num_questions: numQuestions },
    }),
  explainWord: (word: string, sentence: string) =>
    api.post<string>("/api/claude/explain", { word, sentence }),
  getExampleSentence: (word: string, category = "general") =>
    api.post<string>("/api/claude/example", { word, category }),
};

export default api;
