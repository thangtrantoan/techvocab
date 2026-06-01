"use client";

import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { useState } from "react";

// ─────────────────────────────────────────────
// Providers
// ─────────────────────────────────────────────
// Nó là gì?
//   Wrapper component cung cấp TanStack Query context cho toàn bộ app.
//   QueryClientProvider = "kho" lưu trữ cache data của mọi useQuery().
//   Bất kỳ component nào bên trong mới dùng được useQuery(), useMutation().
//
// Tại sao có nó?
//   useQuery() cần truy cập QueryClient để biết: data đã cache chưa?
//   đang loading không? Nếu không có Provider → useQuery() sẽ lỗi.
//
// useState(() => new QueryClient()):
//   Tạo QueryClient 1 lần duy nhất khi component mount.
//   Không dùng useState → tạo mới mỗi lần render → mất hết cache.
//   Dùng lazy initializer (() => new QueryClient()) → chạy 1 lần.
//
// "use client":
//   Báo Next.js đây là Client Component — chạy trên browser.
//   Bắt buộc vì dùng useState (state không tồn tại ở server).
//
// Có thể bỏ không?
//   Không. Bỏ Provider → toàn bộ useQuery/useMutation trong app không hoạt động.
// ─────────────────────────────────────────────
export function Providers({ children }: { children: React.ReactNode }) {
  const [client] = useState(() => new QueryClient());
  return <QueryClientProvider client={client}>{children}</QueryClientProvider>;
}
