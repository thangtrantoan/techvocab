import type { Metadata } from "next";
import "./globals.css";
import { Providers } from "@/components/ui/Providers";
import { Navbar } from "@/components/ui/Navbar";

// ─────────────────────────────────────────────
// metadata
// ─────────────────────────────────────────────
// Nó là gì?
//   Object cấu hình <title> và <meta description> cho trang web.
//   Next.js tự inject vào <head> của HTML — không cần viết thủ công.
//
// Tại sao có nó?
//   title hiển thị trên tab browser và kết quả tìm kiếm Google.
//   description hiển thị dưới title khi Google index trang.
//   Đặt ở layout.tsx → áp dụng mặc định cho mọi trang,
//   từng page có thể override lại nếu muốn.
//
// Có thể bỏ không?
//   Được — trang vẫn chạy, chỉ mất SEO metadata.
// ─────────────────────────────────────────────
export const metadata: Metadata = {
  title: "TechVocab — Learn English Tech Vocabulary",
  description: "Master English technical vocabulary with spaced repetition and AI-powered comprehension quizzes.",
};

// ─────────────────────────────────────────────
// RootLayout
// ─────────────────────────────────────────────
// Nó là gì?
//   Layout gốc bao toàn bộ app — mọi trang đều render bên trong component này.
//   children = nội dung của từng page cụ thể thay vào đây.
//
// Tại sao có nó?
//   Tránh lặp code: Navbar, Providers, global CSS chỉ cần khai báo 1 lần ở đây.
//   Next.js App Router tự động dùng file layout.tsx như "khung" bao mọi page.
//
// Cấu trúc:
//   <Providers>        → cung cấp TanStack Query context
//     <Navbar />       → thanh nav hiển thị mọi trang
//     <main>           → nội dung từng trang (children)
//       {children}
//     </main>
//   </Providers>
//
// Không có "use client":
//   RootLayout là Server Component — render ở server.
//   Providers và Navbar là Client Component → Next.js xử lý tự động.
//
// Có thể bỏ không?
//   Không. Next.js App Router bắt buộc phải có layout.tsx ở root.
// ─────────────────────────────────────────────
export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-gray-50 text-gray-900 antialiased">
        <Providers>
          <Navbar />
          <main className="mx-auto max-w-5xl px-4 py-8">{children}</main>
        </Providers>
      </body>
    </html>
  );
}
