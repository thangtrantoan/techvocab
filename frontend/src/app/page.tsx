import Link from "next/link";

export default function HomePage() {
  const features = [
    {
      href: "/vocab",
      title: "Vocabulary",
      description: "Browse and add English tech words with definitions and examples.",
      icon: "📚",
    },
    {
      href: "/vocab/quiz",
      title: "Daily Quiz",
      description: "Practice words due today using spaced repetition (SM-2 algorithm).",
      icon: "🧠",
    },
    {
      href: "/articles",
      title: "Articles",
      description: "Read English tech articles and generate AI comprehension quizzes.",
      icon: "📰",
    },
    {
      href: "/progress",
      title: "Progress",
      description: "Track your learning streak and review history.",
      icon: "📈",
    },
  ];

  return (
    <div className="space-y-10">
      <div className="text-center space-y-3">
        <h1 className="text-4xl font-bold text-primary-700">TechVocab</h1>
        <p className="text-lg text-gray-600">
          Learn English technical vocabulary — powered by spaced repetition and Claude AI.
        </p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
        {features.map((f) => (
          <Link
            key={f.href}
            href={f.href}
            className="block rounded-xl border border-gray-200 bg-white p-6 shadow-sm hover:shadow-md transition-shadow"
          >
            <div className="text-3xl mb-3">{f.icon}</div>
            <h2 className="text-xl font-semibold mb-1">{f.title}</h2>
            <p className="text-gray-500 text-sm">{f.description}</p>
          </Link>
        ))}
      </div>
    </div>
  );
}
