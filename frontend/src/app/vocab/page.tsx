"use client";

import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { wordsApi, claudeApi } from "@/lib/api";
import type { Word } from "@/types";
import { difficultyLabel } from "@/lib/utils";

// ─────────────────────────────────────────────
// VocabPage
// ─────────────────────────────────────────────
// Nó là gì?
//   Trang /vocab — hiển thị danh sách từ vựng và form thêm từ mới.
//   "use client" → component chạy ở browser vì có state và event handlers.
//
// Tại sao có nó?
//   Trang chính để quản lý từ vựng: xem, thêm, xoá, generate example bằng AI.
// ─────────────────────────────────────────────
export default function VocabPage() {
  // useQueryClient: lấy QueryClient instance để invalidate cache khi cần
  const qc = useQueryClient();

  // ─────────────────────────────────────────────
  // form state
  // ─────────────────────────────────────────────
  // Nó là gì?
  //   useState giữ giá trị hiện tại của form "Add New Word".
  //   Object state — 1 useState cho tất cả fields thay vì 4 useState riêng.
  //
  // Tại sao có nó?
  //   React cần "controlled inputs" — giá trị input phải sync với state.
  //   input value={form.term} + onChange={setForm} = React kiểm soát input.
  //   Không có state → input tự quản lý giá trị → React không biết giá trị là gì.
  // ─────────────────────────────────────────────
  const [form, setForm] = useState({ term: "", definition: "", category: "general", difficulty: 1 });

  // generating: lưu id của từ đang generate example (null = không có)
  // Dùng để disable đúng nút "AI Example" đang chờ, không disable hết
  const [generating, setGenerating] = useState<number | null>(null);

  // ─────────────────────────────────────────────
  // useQuery — lấy danh sách từ
  // ─────────────────────────────────────────────
  // Nó là gì?
  //   Hook của TanStack Query — fetch data, tự cache, tự retry khi lỗi.
  //   queryKey: ["words"] → cache key. Khi invalidate key này → refetch lại.
  //   queryFn: hàm thực sự gọi API → trả về Promise.
  //   data = [] fallback khi data chưa load (tránh lỗi undefined.map).
  //
  // Tại sao dùng useQuery thay vì fetch trong useEffect?
  //   useQuery tự xử lý: loading state, error state, cache, refetch.
  //   useEffect + fetch phải tự code tất cả những thứ đó.
  // ─────────────────────────────────────────────
  const { data: words = [], isLoading } = useQuery<Word[]>({
    queryKey: ["words"],
    queryFn: () => wordsApi.list().then((r) => r.data),
  });

  // ─────────────────────────────────────────────
  // createWord — useMutation
  // ─────────────────────────────────────────────
  // Nó là gì?
  //   useMutation dùng cho actions thay đổi data (POST, PUT, DELETE).
  //   mutationFn: hàm gọi API khi trigger.
  //   onSuccess: chạy sau khi API trả về thành công.
  //
  // onSuccess làm 2 việc:
  //   1. invalidateQueries(["words"]) → TanStack Query refetch lại list
  //      → UI tự cập nhật từ mới xuất hiện mà không cần reload trang
  //   2. Reset form về giá trị mặc định (clear input)
  // ─────────────────────────────────────────────
  const createWord = useMutation({
    mutationFn: () => wordsApi.create(form),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["words"] });
      setForm({ term: "", definition: "", category: "general", difficulty: 1 });
    },
  });

  // ─────────────────────────────────────────────
  // deleteWord — useMutation
  // ─────────────────────────────────────────────
  // Nó là gì?
  //   Mutation xoá từ. mutationFn nhận id làm argument.
  //   Gọi bằng: deleteWord.mutate(word.id)
  //
  // Tại sao invalidate sau khi xoá?
  //   Xoá ở server nhưng UI vẫn đang hiển thị từ cũ trong cache.
  //   invalidate → refetch → UI cập nhật đúng.
  // ─────────────────────────────────────────────
  const deleteWord = useMutation({
    mutationFn: (id: number) => wordsApi.delete(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["words"] }),
  });

  // ─────────────────────────────────────────────
  // generateExample
  // ─────────────────────────────────────────────
  // Nó là gì?
  //   Gọi Claude API để tạo câu ví dụ cho từ vựng.
  //   Dùng async/await thay vì useMutation vì không cần invalidate cache.
  //
  // Tại sao setGenerating(word.id) thay vì setGenerating(true)?
  //   Nếu dùng boolean → click "AI Example" của từ A, mọi nút đều bị disable.
  //   Dùng id → chỉ disable đúng nút của từ đang generate, nút khác vẫn hoạt động.
  //
  // try/finally:
  //   finally chạy dù thành công hay lỗi → đảm bảo setGenerating(null)
  //   luôn được gọi, không bị kẹt ở loading mãi.
  // ─────────────────────────────────────────────
  async function generateExample(word: Word) {
    setGenerating(word.id);
    try {
      const res = await claudeApi.getExampleSentence(word.term, word.category);
      alert(`Example: ${res.data}`);
    } finally {
      setGenerating(null);
    }
  }

  return (
    <div className="space-y-8">
      <h1 className="text-2xl font-bold">Vocabulary</h1>

      {/* Form thêm từ mới — e.preventDefault() ngăn browser reload trang khi submit */}
      <form
        onSubmit={(e) => { e.preventDefault(); createWord.mutate(); }}
        className="grid grid-cols-1 sm:grid-cols-2 gap-3 bg-white p-6 rounded-xl border"
      >
        <h2 className="text-lg font-semibold col-span-full">Add New Word</h2>
        <input
          className="border rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-primary-500"
          placeholder="Term (e.g. middleware)"
          value={form.term}
          onChange={(e) => setForm({ ...form, term: e.target.value })}
          required
        />
        <input
          className="border rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-primary-500"
          placeholder="Definition"
          value={form.definition}
          onChange={(e) => setForm({ ...form, definition: e.target.value })}
          required
        />
        <select
          className="border rounded-lg px-3 py-2"
          value={form.category}
          onChange={(e) => setForm({ ...form, category: e.target.value })}
        >
          <option value="general">General</option>
          <option value="backend">Backend</option>
          <option value="frontend">Frontend</option>
          <option value="devops">DevOps</option>
          <option value="data">Data</option>
        </select>
        <select
          className="border rounded-lg px-3 py-2"
          value={form.difficulty}
          onChange={(e) => setForm({ ...form, difficulty: Number(e.target.value) })}
        >
          <option value={1}>Easy</option>
          <option value={2}>Medium</option>
          <option value={3}>Hard</option>
        </select>
        <button
          type="submit"
          className="col-span-full rounded-lg bg-primary-600 py-2 text-white font-medium hover:bg-primary-700"
        >
          Add Word
        </button>
      </form>

      {/* Hiện loading text khi đang fetch, hiện list khi đã có data */}
      {isLoading ? (
        <p className="text-gray-500">Loading…</p>
      ) : (
        <div className="space-y-3">
          {words.map((word) => (
            <div key={word.id} className="bg-white rounded-xl border p-4 flex items-start justify-between gap-4">
              <div>
                <div className="flex items-center gap-2">
                  <span className="font-semibold text-lg">{word.term}</span>
                  <span className="text-xs bg-gray-100 px-2 py-0.5 rounded-full">{word.category}</span>
                  <span className="text-xs text-gray-400">{difficultyLabel(word.difficulty)}</span>
                </div>
                <p className="text-gray-600 text-sm mt-1">{word.definition}</p>
                {word.example_sentence && (
                  <p className="text-gray-400 text-xs mt-1 italic">"{word.example_sentence}"</p>
                )}
              </div>
              <div className="flex gap-2 shrink-0">
                <button
                  onClick={() => generateExample(word)}
                  disabled={generating === word.id}
                  className="text-xs text-primary-600 hover:underline disabled:opacity-50"
                >
                  {generating === word.id ? "…" : "AI Example"}
                </button>
                <button
                  onClick={() => deleteWord.mutate(word.id)}
                  className="text-xs text-red-400 hover:underline"
                >
                  Delete
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
