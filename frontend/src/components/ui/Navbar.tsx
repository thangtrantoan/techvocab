"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { cn } from "@/lib/utils";

// ─────────────────────────────────────────────
// NAV_LINKS
// ─────────────────────────────────────────────
// Nó là gì?
//   Array chứa danh sách links trên navigation bar.
//   Tách ra ngoài component để không tạo lại mỗi lần Navbar re-render.
//
// Tại sao có nó?
//   Dễ thêm/bớt link mà không đụng vào logic component.
//   Map qua array thay vì viết từng <Link> thủ công — ít lặp code hơn.
// ─────────────────────────────────────────────
const NAV_LINKS = [
  { href: "/", label: "Home" },
  { href: "/vocab", label: "Vocabulary" },
  { href: "/vocab/quiz", label: "Quiz" },
  { href: "/articles", label: "Articles" },
  { href: "/progress", label: "Progress" },
];

// ─────────────────────────────────────────────
// Navbar
// ─────────────────────────────────────────────
// Nó là gì?
//   Component thanh điều hướng cố định ở trên cùng mọi trang.
//   Hiển thị links, highlight link của trang đang xem, có nút logout.
//
// Tại sao có nó?
//   Đặt trong layout.tsx → tự động hiển thị trên MỌI trang mà không cần
//   import lại ở từng page component.
//
// "use client":
//   Bắt buộc vì dùng usePathname() và useRouter() — chỉ hoạt động ở browser.
//   Server không biết user đang ở URL nào.
// ─────────────────────────────────────────────
export function Navbar() {
  // usePathname: trả về URL hiện tại, dùng để highlight link đang active
  const pathname = usePathname();
  // useRouter: dùng để điều hướng bằng code (không phải click link)
  const router = useRouter();

  // ─────────────────────────────────────────────
  // logout
  // ─────────────────────────────────────────────
  // Nó là gì?
  //   Xoá token khỏi localStorage → chuyển hướng về trang login.
  //
  // Tại sao có nó?
  //   Token trong localStorage = "vé vào cửa". Xoá đi → mọi request
  //   sau đó không có token → backend trả 401 → user bị đăng xuất.
  //
  // Có thể thay thế không?
  //   Trong app thực tế nên thêm bước gọi API logout để blacklist token phía server.
  //   Hiện tại chỉ xoá phía client — token vẫn valid đến khi hết hạn.
  // ─────────────────────────────────────────────
  function logout() {
    localStorage.removeItem("access_token");
    router.push("/login");
  }

  return (
    <nav className="border-b bg-white px-4">
      <div className="mx-auto max-w-5xl flex items-center justify-between h-14">
        <div className="flex items-center gap-6">
          <span className="font-bold text-primary-700">TechVocab</span>
          {NAV_LINKS.map((link) => (
            <Link
              key={link.href}
              href={link.href}
              className={cn(
                "text-sm hover:text-primary-600 transition-colors",
                // So sánh pathname hiện tại với href của link
                // → đúng thì in đậm và đổi màu xanh (active state)
                pathname === link.href ? "text-primary-700 font-semibold" : "text-gray-600"
              )}
            >
              {link.label}
            </Link>
          ))}
        </div>
        <button onClick={logout} className="text-sm text-gray-400 hover:text-gray-600">
          Logout
        </button>
      </div>
    </nav>
  );
}
