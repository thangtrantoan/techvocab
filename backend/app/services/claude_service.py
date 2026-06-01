import json

import anthropic

from app.config import settings
from app.schemas.quiz import QuizQuestion

# ─────────────────────────────────────────────
# client
# ─────────────────────────────────────────────
# Nó là gì?
#   Object kết nối đến Anthropic API. Tạo 1 lần khi module load,
#   dùng lại cho tất cả function trong file này.
#
# Tại sao có nó?
#   Không tạo client mới mỗi lần gọi function — tốn kém và chậm.
#   1 client dùng chung = hiệu quả hơn.
#
# Có thể bỏ không?
#   Không. Thiếu client thì không gọi được Claude API.
#   API key đọc từ settings (từ .env file) — không bao giờ hardcode trực tiếp.
# ─────────────────────────────────────────────
client = anthropic.Anthropic(api_key=settings.anthropic_api_key)


# ─────────────────────────────────────────────
# generate_quiz_questions
# ─────────────────────────────────────────────
# Nó là gì?
#   Gửi nội dung bài báo đến Claude → nhận về danh sách câu hỏi trắc nghiệm.
#   Flow: article_content → prompt → Claude API → JSON string → parse → list[QuizQuestion]
#
# Tại sao có nó?
#   Tạo câu hỏi comprehension thủ công rất tốn thời gian.
#   Claude đọc hiểu bài và tự tạo câu hỏi phù hợp trong vài giây.
#
# Kỹ thuật quan trọng trong prompt:
#   "Return ONLY the JSON array, no other text" — ép Claude không giải thích
#   thêm gì, chỉ trả đúng format để json.loads() parse được.
#   Nếu Claude trả về "Here is the JSON: [...]" thì json.loads() sẽ lỗi.
#
# Có thể bỏ không?
#   Được — app vẫn chạy nhưng mất tính năng AI quiz từ bài đọc.
#   Có thể thay bằng OpenAI API hoặc Gemini với cùng logic, chỉ đổi client.
# ─────────────────────────────────────────────
def generate_quiz_questions(article_content: str, num_questions: int = 5) -> list[QuizQuestion]:
    prompt = f"""Read the following English tech article and generate {num_questions} multiple-choice comprehension questions.

Article:
{article_content}

Return a JSON array with this exact structure:
[
  {{
    "question": "...",
    "options": ["A. ...", "B. ...", "C. ...", "D. ..."],
    "correct_index": 0,
    "explanation": "..."
  }}
]

Rules:
- Questions test reading comprehension and vocabulary in context
- Each question has exactly 4 options (index 0-3)
- correct_index is the 0-based index of the correct answer
- explanation briefly explains why the answer is correct
- Return ONLY the JSON array, no other text"""

    message = client.messages.create(
        model=settings.claude_model,
        max_tokens=2048,
        messages=[{"role": "user", "content": prompt}],
    )

    # Claude trả về text → parse thành Python list → chuyển thành Pydantic objects
    raw = message.content[0].text.strip()
    data = json.loads(raw)
    return [QuizQuestion(**item) for item in data]


# ─────────────────────────────────────────────
# explain_word_in_context
# ─────────────────────────────────────────────
# Nó là gì?
#   Gửi 1 từ + câu ví dụ đến Claude → nhận giải thích ngắn gọn phù hợp
#   với người học tiếng Anh người Việt làm tech.
#
# Tại sao có nó?
#   Từ điển thông thường cho định nghĩa chung chung.
#   Claude giải thích nghĩa của từ TRONG NGỮCẢNH cụ thể của câu đó
#   và điều chỉnh cách giải thích cho người học tech Việt Nam.
#
# Có thể bỏ không?
#   Được — tính năng phụ, app vẫn hoạt động bình thường.
# ─────────────────────────────────────────────
def explain_word_in_context(word: str, sentence: str) -> str:
    message = client.messages.create(
        model=settings.claude_model,
        max_tokens=512,
        messages=[
            {
                "role": "user",
                "content": (
                    f'Explain the word "{word}" as used in this sentence: "{sentence}". '
                    "Keep the explanation concise (2-3 sentences) and suitable for a Vietnamese tech learner."
                ),
            }
        ],
    )
    return message.content[0].text.strip()


# ─────────────────────────────────────────────
# generate_example_sentence
# ─────────────────────────────────────────────
# Nó là gì?
#   Yêu cầu Claude tạo 1 câu ví dụ tự nhiên cho từ vựng trong ngữ cảnh tech.
#   Ví dụ: từ "middleware" trong context "backend" → câu ví dụ thực tế về middleware.
#
# Tại sao có nó?
#   Example sentence tự tạo thường gượng gạo.
#   Claude tạo câu tự nhiên, đúng ngữ cảnh tech, dễ nhớ hơn.
#   User click "AI Example" trong vocab list → gọi endpoint này.
#
# Có thể bỏ không?
#   Được. Có thể để user tự nhập example sentence khi add word.
# ─────────────────────────────────────────────
def generate_example_sentence(word: str, category: str) -> str:
    message = client.messages.create(
        model=settings.claude_model,
        max_tokens=256,
        messages=[
            {
                "role": "user",
                "content": (
                    f'Write one natural example sentence for the word "{word}" in a {category} context. '
                    "The sentence should be clear and educational. Return only the sentence."
                ),
            }
        ],
    )
    return message.content[0].text.strip()
