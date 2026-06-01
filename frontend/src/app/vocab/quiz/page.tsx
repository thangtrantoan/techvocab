"use client";

import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { quizApi } from "@/lib/api";
import type { Word, QuizResult } from "@/types";
import { cn } from "@/lib/utils";

// ─────────────────────────────────────────────
// QUALITY_LABELS
// ─────────────────────────────────────────────
// Nó là gì?
//   Config các nút đánh giá mức độ nhớ — ánh xạ SM-2 quality score (1-5)
//   thành label và màu sắc thân thiện với người dùng.
//
// Tại sao có nó?
//   Tách data ra khỏi JSX → dễ thêm/sửa label mà không đụng vào UI logic.
//   Map qua array thay vì 5 button riêng lẻ.
// ─────────────────────────────────────────────
const QUALITY_LABELS = [
  { value: 5, label: "Perfect", color: "bg-green-500" },
  { value: 4, label: "Good",    color: "bg-green-400" },
  { value: 3, label: "OK",      color: "bg-yellow-400" },
  { value: 2, label: "Hard",    color: "bg-orange-400" },
  { value: 1, label: "Again",   color: "bg-red-400" },
];

// ─────────────────────────────────────────────
// QuizPage
// ─────────────────────────────────────────────
// Nó là gì?
//   Trang /vocab/quiz — giao diện flashcard luyện từ vựng kiểu SM-2.
//   Flow: hiện từ → user click "Show Definition" → đọc → đánh giá nhớ → từ tiếp theo.
// ─────────────────────────────────────────────
export default function QuizPage() {
  const qc = useQueryClient();

  // index: đang ôn từ thứ mấy trong danh sách
  const [index, setIndex] = useState(0);

  // revealed: đã lật thẻ chưa (true = đang thấy definition)
  const [revealed, setRevealed] = useState(false);

  // lastResult: kết quả SM-2 của từ cuối cùng (dùng hiển thị message khi xong)
  const [lastResult, setLastResult] = useState<QuizResult | null>(null);

  // done: đã ôn hết toàn bộ từ trong session chưa
  const [done, setDone] = useState(false);

  // ─────────────────────────────────────────────
  // useQuery — lấy từ cần ôn hôm nay
  // ─────────────────────────────────────────────
  // queryKey: ["quiz-due"] — cùng key với ProgressPage → share cache,
  // khi invalidate ở đây thì ProgressPage cũng tự cập nhật.
  // ─────────────────────────────────────────────
  const { data: words = [], isLoading } = useQuery<Word[]>({
    queryKey: ["quiz-due"],
    queryFn: () => quizApi.getDueWords().then((r) => r.data),
  });

  // ─────────────────────────────────────────────
  // submit — useMutation
  // ─────────────────────────────────────────────
  // Nó là gì?
  //   Gửi kết quả đánh giá (quality) lên backend → backend tính SM-2 → lưu vào DB.
  //
  // onSuccess logic:
  //   1. Lưu result để hiển thị message nếu đây là từ cuối
  //   2. Reset revealed = false → card lật lại để ôn từ tiếp theo
  //   3. Nếu hết từ → setDone(true) + invalidate cache (cập nhật ProgressPage)
  //   4. Nếu còn từ → tăng index lên 1
  //
  // Tại sao không setIndex(index + 1)?
  //   Dùng setIndex(i => i + 1) — functional update, đảm bảo lấy giá trị
  //   mới nhất của index dù có async operations ở giữa.
  // ─────────────────────────────────────────────
  const submit = useMutation({
    mutationFn: (quality: number) =>
      quizApi.submit({ word_id: words[index].id, quality }).then((r) => r.data as QuizResult),
    onSuccess: (result) => {
      setLastResult(result);
      setRevealed(false);
      if (index + 1 >= words.length) {
        setDone(true);
        qc.invalidateQueries({ queryKey: ["quiz-due"] });
      } else {
        setIndex((i) => i + 1);
      }
    },
  });

  // Early returns — render khác nhau tuỳ trạng thái
  // Đây là pattern phổ biến trong React: xử lý edge cases trước, render chính sau
  if (isLoading) return <p className="text-gray-500">Loading today's words…</p>;
  if (words.length === 0) return (
    <div className="text-center py-20 space-y-3">
      <p className="text-2xl">🎉</p>
      <p className="text-xl font-semibold">No words due today!</p>
      <p className="text-gray-500">Come back tomorrow to keep your streak.</p>
    </div>
  );
  if (done) return (
    <div className="text-center py-20 space-y-3">
      <p className="text-2xl">✅</p>
      <p className="text-xl font-semibold">Session complete!</p>
      {lastResult && <p className="text-gray-500">{lastResult.message}</p>}
    </div>
  );

  const word = words[index];

  return (
    <div className="max-w-lg mx-auto space-y-6">
      {/* Progress indicator — "Word 2 of 8" */}
      <div className="flex justify-between text-sm text-gray-400">
        <span>Word {index + 1} of {words.length}</span>
        <span className="font-medium text-primary-600">{word.category}</span>
      </div>

      {/* Flashcard — chứa từ và definition (ẩn/hiện theo revealed state) */}
      <div className="bg-white rounded-2xl border shadow-sm p-8 text-center space-y-4 min-h-[240px] flex flex-col items-center justify-center">
        <p className="text-3xl font-bold">{word.term}</p>

        {/* Chưa lật thẻ → hiện nút, đã lật → hiện definition */}
        {!revealed ? (
          <button
            onClick={() => setRevealed(true)}
            className="mt-4 rounded-lg border border-primary-500 px-6 py-2 text-primary-600 hover:bg-primary-50"
          >
            Show Definition
          </button>
        ) : (
          <div className="space-y-2 text-center">
            <p className="text-gray-700">{word.definition}</p>
            {word.example_sentence && (
              <p className="text-gray-400 text-sm italic">"{word.example_sentence}"</p>
            )}
          </div>
        )}
      </div>

      {/* Nút đánh giá — chỉ hiển thị sau khi đã lật thẻ */}
      {revealed && (
        <div>
          <p className="text-center text-sm text-gray-500 mb-3">How well did you remember?</p>
          <div className="flex gap-2 justify-center flex-wrap">
            {QUALITY_LABELS.map((q) => (
              <button
                key={q.value}
                onClick={() => submit.mutate(q.value)}
                disabled={submit.isPending} // disable khi đang gửi API
                className={cn(
                  "rounded-lg px-4 py-2 text-white text-sm font-medium hover:opacity-90 disabled:opacity-50",
                  q.color
                )}
              >
                {q.label}
              </button>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
