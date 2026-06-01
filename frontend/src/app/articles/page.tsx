"use client";

import { useQuery } from "@tanstack/react-query";
import Link from "next/link";
import { articlesApi } from "@/lib/api";
import type { Article } from "@/types";
import { difficultyLabel } from "@/lib/utils";

export default function ArticlesPage() {
  const { data: articles = [], isLoading } = useQuery<Article[]>({
    queryKey: ["articles"],
    queryFn: () => articlesApi.list().then((r) => r.data),
  });

  if (isLoading) return <p className="text-gray-500">Loading articles…</p>;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Articles</h1>
        <Link
          href="/articles/new"
          className="rounded-lg bg-primary-600 px-4 py-2 text-white text-sm font-medium hover:bg-primary-700"
        >
          + Add Article
        </Link>
      </div>

      {articles.length === 0 ? (
        <p className="text-gray-500 text-center py-16">No articles yet. Add one to start reading!</p>
      ) : (
        <div className="space-y-4">
          {articles.map((article) => (
            <Link
              key={article.id}
              href={`/articles/${article.id}`}
              className="block bg-white rounded-xl border p-5 hover:shadow-md transition-shadow"
            >
              <div className="flex items-center gap-2 mb-1">
                <span className="text-xs bg-gray-100 px-2 py-0.5 rounded-full">{article.category}</span>
                <span className="text-xs text-gray-400">{difficultyLabel(article.difficulty)}</span>
              </div>
              <h2 className="font-semibold text-lg">{article.title}</h2>
              <p className="text-gray-500 text-sm mt-1 line-clamp-2">{article.content}</p>
              <p className="text-xs text-gray-400 mt-2">
                {new Date(article.created_at).toLocaleDateString()}
              </p>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
