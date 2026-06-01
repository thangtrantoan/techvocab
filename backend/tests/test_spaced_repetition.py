from app.services.spaced_repetition import calculate_sm2

# ─────────────────────────────────────────────
# Về file test này:
# ─────────────────────────────────────────────
# Nó là gì?
#   File chứa các unit tests cho SM-2 algorithm.
#   pytest tự tìm file có tên bắt đầu bằng "test_" và chạy tất cả
#   function có tên bắt đầu bằng "test_".
#
# Tại sao có nó?
#   SM-2 là logic phức tạp với nhiều trường hợp — test đảm bảo
#   không ai vô tình sửa code làm hỏng thuật toán.
#   Test này không cần DB, không cần HTTP — chạy nhanh, test pure Python.
#
# Cách chạy:
#   pytest tests/test_spaced_repetition.py -v
#   (-v = verbose, in tên từng test thay vì chỉ dấu chấm)
# ─────────────────────────────────────────────


# ─────────────────────────────────────────────
# test_first_correct_answer
# ─────────────────────────────────────────────
# Kiểm tra: lần đầu tiên học từ, trả lời đúng tốt (quality=5)
# Kỳ vọng:
#   - repetitions tăng từ 0 lên 1
#   - interval_days = 1 (ôn lại ngày mai — lần đầu luôn vậy)
#   - easiness_factor tăng lên vì trả lời quá tốt
# ─────────────────────────────────────────────
def test_first_correct_answer():
    result = calculate_sm2(quality=5, repetitions=0, easiness_factor=2.5, interval_days=1)
    assert result.repetitions == 1
    assert result.interval_days == 1
    assert result.easiness_factor > 2.5


# ─────────────────────────────────────────────
# test_second_correct_answer
# ─────────────────────────────────────────────
# Kiểm tra: lần thứ 2 trả lời đúng (repetitions=1 → lần này là lần 2)
# Kỳ vọng:
#   - repetitions tăng lên 2
#   - interval_days = 6 (theo quy tắc SM-2: lần 2 đúng → ôn sau 6 ngày)
# ─────────────────────────────────────────────
def test_second_correct_answer():
    result = calculate_sm2(quality=4, repetitions=1, easiness_factor=2.5, interval_days=1)
    assert result.repetitions == 2
    assert result.interval_days == 6


# ─────────────────────────────────────────────
# test_wrong_answer_resets
# ─────────────────────────────────────────────
# Kiểm tra: đã học 5 lần thành công (interval=30 ngày), nhưng lần này quên (quality=1)
# Kỳ vọng:
#   - repetitions reset về 0 (bắt đầu lại từ đầu)
#   - interval_days reset về 1 (ôn lại ngay ngày mai)
# ─────────────────────────────────────────────
def test_wrong_answer_resets():
    result = calculate_sm2(quality=1, repetitions=5, easiness_factor=2.5, interval_days=30)
    assert result.repetitions == 0
    assert result.interval_days == 1


# ─────────────────────────────────────────────
# test_easiness_factor_minimum
# ─────────────────────────────────────────────
# Kiểm tra: easiness_factor không bao giờ xuống dưới 1.3 dù trả lời tệ thế nào
# Kỳ vọng:
#   - easiness_factor >= 1.3 (giới hạn sàn trong thuật toán SM-2)
# Tại sao quan trọng:
#   Nếu không có giới hạn này → easiness_factor có thể về 0 hoặc âm
#   → interval_days = 0 → app bị lỗi hoặc hỏi từ liên tục không dừng.
# ─────────────────────────────────────────────
def test_easiness_factor_minimum():
    result = calculate_sm2(quality=0, repetitions=0, easiness_factor=1.3, interval_days=1)
    assert result.easiness_factor >= 1.3
