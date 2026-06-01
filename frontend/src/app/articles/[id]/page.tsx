"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { articlesApi, claudeApi } from "@/lib/api";
import type { Article, QuizQuestion } from "@/types";
import { cn } from "@/lib/utils";

// ─────────────────────────────────────────────
// ArticleDetailPage
// ─────────────────────────────────────────────
// Nó là gì?
//   Trang /articles/[id] — đọc bài và generate AI quiz.
//   [id] trong tên folder = dynamic route — Next.js tự truyền id vào params.
//   Ví dụ: /articles/3 → params.id = "3"
//
// Tại sao có nó?
//   Mỗi bài đọc cần trang riêng để hiển thị đầy đủ nội dung + quiz.
//   Dynamic route cho phép 1 file page.tsx phục vụ vô số bài khác nhau.
// ─────────────────────────────────────────────
export default function ArticleDetailPage({ params }: { params: { id: string } }) {
  // params.id là string (URL luôn là string) → ép sang number để gọi API
  const articleId = Number(params.id);

  // questions: danh sách câu hỏi Claude đã generate (rỗng = chưa generate)
  const [questions, setQuestions] = useState<QuizQuestion[]>([]);

  // generating: đang chờ Claude trả lời (dùng để hiện spinner trên nút)
  const [generating, setGenerating] = useState(false);

  // answers: lưu lựa chọn của user theo index câu hỏi
  // Record<number, number> = { 0: 2, 1: 0, 2: 3 }
  // key = index câu hỏi, value = index option đã chọn
  const [answers, setAnswers] = useState<Record<number, number>>({});

  // submitted: đã nộp bài chưa — khi true thì hiện màu đúng/sai và explanation
  const [submitted, setSubmitted] = useState(false);

  // ─────────────────────────────────────────────
  // useQuery — lấy nội dung bài đọc
  // ─────────────────────────────────────────────
  // queryKey: ["article", articleId] — cache riêng cho từng bài
  // Nếu user quay lại bài đã xem → lấy từ cache, không fetch lại
  // ─────────────────────────────────────────────
  const { data: article, isLoading } = useQuery<Article>({
    queryKey: ["article", articleId],
    queryFn: () => articlesApi.get(articleId).then((r) => r.data),
  });

  // ─────────────────────────────────────────────
  // generateQuiz
  // ─────────────────────────────────────────────
  // Nó là gì?
  //   Gọi Claude API để tạo câu hỏi từ bài đọc.
  //   Reset state cũ (answers, submitted) trước khi generate mới.
  //
  // Tại sao không dùng useMutation?
  //   generateQuiz không invalidate cache nào → async/await đơn giản hơn.
  //   useMutation phù hợp hơn khi cần sync với cache của useQuery.
  //
  // try/finally:
  //   finally luôn chạy dù API thành công hay fail
  //   → đảm bảo setGenerating(false) không bao giờ bị bỏ sót.
  // ─────────────────────────────────────────────
  async function generateQuiz() {
    setGenerating(true);
    setAnswers({});      // xoá đáp án cũ
    setSubmitted(false); // reset trạng thái đã nộp
    try {
      const res = await claudeApi.generateArticleQuiz(articleId, 5);
      setQuestions(res.data);
    } finally {
      setGenerating(false);
    }
  }

  // ─────────────────────────────────────────────
  // score
  // ─────────────────────────────────────────────
  // Nó là gì?
  //   Đếm số câu trả lời đúng bằng cách so sánh answers với correct_index.
  //   filter trả về array các câu đúng → .length = số câu đúng.
  //
  // answers[i] === q.correct_index:
  //   answers[i] = option user chọn cho câu i
  //   q.correct_index = option đúng theo Claude
  // ─────────────────────────────────────────────
  function score() {
    return questions.filter((q, i) => answers[i] === q.correct_index).length;
  }

  if (isLoading) return <p className="text-gray-500">Loading…</p>;
  if (!article) return <p className="text-red-500">Article not found.</p>;

  return (
    <div className="max-w-3xl mx-auto space-y-8">
      <div>
        <span className="text-xs bg-gray-100 px-2 py-0.5 rounded-full">{article.category}</span>
        <h1 className="text-3xl font-bold mt-2">{article.title}</h1>
        {article.source_url && (
          <a href={article.source_url} target="_blank" className="text-xs text-primary-600 hover:underline">
            Source ↗
          </a>
        )}
      </div>

      {/* Nội dung bài đọc — whitespace-pre-wrap giữ nguyên xuống dòng */}
      <div className="prose prose-gray max-w-none whitespace-pre-wrap text-gray-700 leading-relaxed">
        {article.content}
      </div>

      <div className="border-t pt-6 space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="text-xl font-semibold">Comprehension Quiz</h2>
          <button
            onClick={generateQuiz}
            disabled={generating}
            className="rounded-lg bg-primary-600 px-4 py-2 text-white text-sm font-medium hover:bg-primary-700 disabled:opacity-50"
          >
            {generating ? "Claude is thinking…" : "Generate Quiz with AI"}
          </button>
        </div>

        {questions.length > 0 && (
          <div className="space-y-6">
            {questions.map((q, qi) => (
              <div key={qi} className="bg-white rounded-xl border p-5 space-y-3">
                <p className="font-medium">{qi + 1}. {q.question}</p>
                <div className="space-y-2">
                  {q.options.map((opt, oi) => {
                    const selected = answers[qi] === oi;
                    const isCorrect = oi === q.correct_index;
                    return (
                      <button
                        key={oi}
                        // !submitted → chỉ cho chọn khi chưa nộp
                        onClick={() => !submitted && setAnswers({ ...answers, [qi]: oi })}
                        className={cn(
                          "w-full text-left rounded-lg border px-4 py-2 text-sm transition-colors",
                          // Đang chọn, chưa nộp → viền xanh
                          selected && !submitted && "border-primary-500 bg-primary-50",
                          // Sau khi nộp: đúng → xanh lá, sai → đỏ
                          submitted && isCorrect && "border-green-500 bg-green-50",
                          submitted && selected && !isCorrect && "border-red-400 bg-red-50",
                          !selected && !submitted && "hover:bg-gray-50"
                        )}
                      >
                        {opt}
                      </button>
                    );
                  })}
                </div>
                {/* Hiện explanation sau khi nộp bài */}
                {submitted && (
                  <p className="text-xs text-gray-500 italic">{q.explanation}</p>
                )}
              </div>
            ))}

            {/* Nút Submit — disable khi chưa trả lời đủ câu */}
            {!submitted ? (
              <button
                onClick={() => setSubmitted(true)}
                disabled={Object.keys(answers).length < questions.length}
                className="rounded-lg bg-green-600 px-6 py-2 text-white font-medium hover:bg-green-700 disabled:opacity-50"
              >
                Submit Answers
              </button>
            ) : (
              <div className="bg-white rounded-xl border p-4 text-center">
                <p className="text-xl font-bold">Score: {score()} / {questions.length}</p>
                <p className="text-gray-500 text-sm mt-1">
                  {score() === questions.length ? "Perfect! Excellent reading comprehension." : "Keep practicing!"}
                </p>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
