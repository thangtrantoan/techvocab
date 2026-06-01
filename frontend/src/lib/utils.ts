import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

// ─────────────────────────────────────────────
// cn
// ─────────────────────────────────────────────
// Nó là gì?
//   Helper gộp Tailwind class names an toàn.
//   clsx: xử lý điều kiện — cn("text-red", isError && "bg-red") → bỏ false
//   twMerge: giải quyết conflict Tailwind — "p-2 p-4" → "p-4" (lấy cái sau)
//
// Tại sao có nó?
//   Tailwind dùng string class names → khi có logic điều kiện dễ bị conflict.
//   Ví dụ: "bg-red-500 bg-green-500" → không rõ màu nào thắng.
//   twMerge giải quyết bằng cách giữ class cuối cùng của cùng 1 property.
//
// Cách dùng:
//   cn("base-class", condition && "conditional-class", "another-class")
//
// Có thể bỏ không?
//   Không nên. Rất nhiều component dùng cn() để xử lý class động.
//   Bỏ đi phải tự concat string — dễ bug với Tailwind conflict.
// ─────────────────────────────────────────────
export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

// ─────────────────────────────────────────────
// difficultyLabel
// ─────────────────────────────────────────────
// Nó là gì?
//   Chuyển số difficulty (1, 2, 3) thành text hiển thị ("Easy", "Medium", "Hard").
//   Dùng array index lookup thay vì if/else hoặc switch.
//   Index 0 để trống ("") vì difficulty bắt đầu từ 1, không phải 0.
//   ?? "Unknown" → fallback nếu level không phải 1, 2, 3.
//
// Tại sao có nó?
//   Số 1, 2, 3 trong DB không có nghĩa với người dùng.
//   Dùng ở nhiều chỗ (vocab list, articles) → tách ra utils thay vì lặp logic.
//
// Có thể thay thế không?
//   Có thể dùng object: { 1: "Easy", 2: "Medium", 3: "Hard" }[level]
//   Hoặc switch/if-else. Array lookup ngắn gọn hơn cho trường hợp này.
// ─────────────────────────────────────────────
export function difficultyLabel(level: number): string {
  return ["", "Easy", "Medium", "Hard"][level] ?? "Unknown";
}
