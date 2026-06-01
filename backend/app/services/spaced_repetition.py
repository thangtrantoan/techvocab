from dataclasses import dataclass
from datetime import UTC, datetime, timedelta


# ─────────────────────────────────────────────
# SM2Result
# ─────────────────────────────────────────────
# Nó là gì?
#   Dataclass — kiểu như class nhưng nhẹ hơn, chỉ để chứa data.
#   @dataclass tự generate __init__, __repr__ dựa trên các field.
#   Dùng để đóng gói kết quả trả về từ hàm calculate_sm2.
#
# Tại sao có nó?
#   Thay vì trả về tuple (repetitions, easiness_factor, interval_days, next_review_at)
#   → dễ nhầm thứ tự → dùng dataclass để truy cập bằng tên: result.interval_days
#
# Có thể bỏ không?
#   Có thể thay bằng dict hoặc Pydantic model, nhưng dataclass gọn hơn cho
#   internal use (không cần serialize ra JSON).
# ─────────────────────────────────────────────
@dataclass
class SM2Result:
    repetitions: int       # đã ôn bao nhiêu lần liên tiếp thành công
    easiness_factor: float # hệ số dễ (2.5 = bình thường, càng cao càng ôn thưa hơn)
    interval_days: int     # bao nhiêu ngày nữa thì ôn lại
    next_review_at: datetime  # timestamp cụ thể lần ôn tiếp theo


# ─────────────────────────────────────────────
# calculate_sm2
# ─────────────────────────────────────────────
# Nó là gì?
#   Thuật toán SM-2 (SuperMemo 2) — thuật toán spaced repetition nổi tiếng nhất.
#   Anki, Duolingo đều dùng biến thể của thuật toán này.
#
#   Logic cốt lõi:
#   - Nếu nhớ tốt (quality >= 3): kéo dài khoảng cách ôn tập
#   - Nếu quên (quality < 3): reset về ngày 1, ôn lại ngay
#   - easiness_factor tăng khi nhớ dễ, giảm khi hay quên
#
#   Ví dụ thực tế với từ "middleware":
#   Lần 1: nhớ tốt (quality=4) → ôn lại sau 1 ngày
#   Lần 2: nhớ tốt (quality=5) → ôn lại sau 6 ngày
#   Lần 3: nhớ tốt (quality=5) → ôn lại sau 15 ngày
#   Lần 4: quên (quality=1)    → reset, ôn lại ngay ngày mai
#
# Tại sao có nó?
#   Ôn tập đều đặn mỗi ngày không hiệu quả bằng ôn đúng lúc sắp quên.
#   SM-2 tối ưu thời điểm ôn để nhớ lâu nhất với ít thời gian nhất.
#
# Có thể bỏ không?
#   Có thể thay bằng thuật toán đơn giản hơn (ôn mỗi ngày cố định)
#   hoặc FSRS (thuật toán mới hơn, Anki đang dùng). SM-2 vẫn đủ tốt cho project học.
#
# Input:
#   quality: int — người dùng tự đánh giá 0-5 (5=nhớ hoàn hảo, 0=quên hoàn toàn)
# ─────────────────────────────────────────────
def calculate_sm2(
    quality: int,
    repetitions: int,
    easiness_factor: float,
    interval_days: int,
) -> SM2Result:
    if quality < 3:
        # Quên rồi → reset về đầu, ôn lại ngay ngày mai
        repetitions = 0
        interval_days = 1
    else:
        # Nhớ được → kéo dài khoảng cách theo schedule chuẩn SM-2
        if repetitions == 0:
            interval_days = 1      # lần đầu nhớ đúng → ôn lại ngày mai
        elif repetitions == 1:
            interval_days = 6      # lần 2 nhớ đúng → ôn lại sau 6 ngày
        else:
            interval_days = round(interval_days * easiness_factor)  # nhân dần
        repetitions += 1

    # Cập nhật easiness_factor — công thức gốc của SM-2
    # quality càng thấp → easiness_factor giảm → khoảng cách ôn ngắn lại
    easiness_factor = max(
        1.3,  # giới hạn tối thiểu để không bao giờ ôn dày đặc quá
        easiness_factor + 0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02),
    )

    next_review_at = datetime.now(UTC) + timedelta(days=interval_days)

    return SM2Result(
        repetitions=repetitions,
        easiness_factor=round(easiness_factor, 2),
        interval_days=interval_days,
        next_review_at=next_review_at,
    )
