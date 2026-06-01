"use client";

import { useQuery } from "@tanstack/react-query";
import { quizApi, wordsApi } from "@/lib/api";
import type { Word } from "@/types";

// ─────────────────────────────────────────────
// ProgressPage
// ─────────────────────────────────────────────
// Nó là gì?
//   Trang /progress — dashboard hiển thị thống kê học tập của user.
//   Gọi 2 API song song để tính: tổng từ, từ đến hạn, từ đã thuộc.
//
// Tại sao có nó?
//   User cần biết mình đang tiến triển thế nào để duy trì động lực.
// ─────────────────────────────────────────────
export default function ProgressPage() {
  // ─────────────────────────────────────────────
  // 2 useQuery chạy song song
  // ─────────────────────────────────────────────
  // React render component → cả 2 useQuery đều được gọi cùng lúc.
  // Không phải tuần tự: không cần đợi dueWords xong mới fetch allWords.
  // TanStack Query tự xử lý concurrency.
  //
  // queryKey ["quiz-due"] và ["words"] → share cache với QuizPage và VocabPage.
  // Nếu đã fetch ở trang khác → lấy ngay từ cache, không fetch lại.
  // ─────────────────────────────────────────────
  const { data: dueWords = [] } = useQuery<Word[]>({
    queryKey: ["quiz-due"],
    queryFn: () => quizApi.getDueWords().then((r) => r.data),
  });

  const { data: allWords = [] } = useQuery<Word[]>({
    queryKey: ["words"],
    queryFn: () => wordsApi.list().then((r) => r.data),
  });

  return (
    <div className="space-y-8">
      <h1 className="text-2xl font-bold">Your Progress</h1>

      {/* 3 StatCard hiển thị số liệu tổng quan */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <StatCard label="Total Words" value={allWords.length} color="bg-blue-50 text-blue-700" />
        <StatCard label="Due Today" value={dueWords.length} color="bg-orange-50 text-orange-700" />
        <StatCard
          label="Mastered"
          // "Mastered" = tổng từ - từ đang cần ôn (đơn giản hoá, không hoàn toàn chính xác)
          value={allWords.length - dueWords.length}
          color="bg-green-50 text-green-700"
        />
      </div>

      {/* Chỉ hiển thị list từ đến hạn nếu có */}
      {dueWords.length > 0 && (
        <div>
          <h2 className="text-lg font-semibold mb-3">Words Due for Review</h2>
          <div className="space-y-2">
            {dueWords.map((w) => (
              <div key={w.id} className="bg-white border rounded-lg px-4 py-3 flex justify-between items-center">
                <span className="font-medium">{w.term}</span>
                <span className="text-xs text-gray-400">{w.category}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

// ─────────────────────────────────────────────
// StatCard
// ─────────────────────────────────────────────
// Nó là gì?
//   Component nhỏ tái sử dụng — hiển thị 1 con số thống kê với label và màu.
//   Đặt trong cùng file vì chỉ dùng ở đây, không cần file riêng.
//
// Tại sao có nó?
//   3 cards có cùng cấu trúc HTML, chỉ khác label/value/color.
//   Tách ra component → không lặp code, dễ sửa layout của cả 3 cùng lúc.
//
// Có thể bỏ không?
//   Có thể inline HTML trực tiếp, nhưng sẽ lặp code 3 lần.
//   Nếu dùng ở nhiều trang → nên chuyển sang components/ui/StatCard.tsx.
// ─────────────────────────────────────────────
function StatCard({ label, value, color }: { label: string; value: number; color: string }) {
  return (
    <div className={`rounded-xl p-6 space-y-1 ${color}`}>
      <p className="text-3xl font-bold">{value}</p>
      <p className="text-sm font-medium opacity-80">{label}</p>
    </div>
  );
}
