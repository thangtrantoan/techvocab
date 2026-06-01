from datetime import UTC, datetime, timedelta

from jose import jwt
from passlib.context import CryptContext

from app.config import settings

# ─────────────────────────────────────────────
# pwd_context
# ─────────────────────────────────────────────
# Nó là gì?
#   Object cấu hình thuật toán mã hoá password. schemes=["bcrypt"] nghĩa là
#   dùng bcrypt — thuật toán hash password phổ biến và an toàn nhất hiện tại.
#   deprecated="auto" → tự động báo nếu password dùng thuật toán cũ hơn.
#
# Tại sao có nó?
#   Không bao giờ lưu plain text password vào DB.
#   Nếu DB bị hack → hacker chỉ thấy chuỗi hash, không lấy được password thật.
#   bcrypt có "salt" ngẫu nhiên → cùng 1 password hash ra chuỗi khác nhau mỗi lần.
#
# Có thể thay thế không?
#   Có thể dùng argon2 (mạnh hơn bcrypt) nhưng bcrypt đã quá đủ cho hầu hết app.
#   KHÔNG được dùng md5/sha1 để hash password — quá yếu, dễ bị brute-force.
# ─────────────────────────────────────────────
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# ─────────────────────────────────────────────
# hash_password
# ─────────────────────────────────────────────
# Nó là gì?
#   Nhận plain text password → trả về chuỗi hash bcrypt.
#   Ví dụ: "mypassword123" → "$2b$12$randomsalt...hashedresult"
#
# Tại sao có nó?
#   Gọi mỗi khi user đăng ký. Hash xong mới lưu vào DB.
#   Quá trình hash 1 chiều — không thể "giải mã" ngược lại.
#
# Có thể bỏ không?
#   Không. Bỏ đi và lưu plain text password là lỗi bảo mật nghiêm trọng.
# ─────────────────────────────────────────────
def hash_password(password: str) -> str:
    return pwd_context.hash(password)


# ─────────────────────────────────────────────
# verify_password
# ─────────────────────────────────────────────
# Nó là gì?
#   So sánh plain text password người dùng nhập với hash đã lưu trong DB.
#   Trả về True nếu khớp, False nếu không.
#   KHÔNG giải mã hash — bcrypt hash lại plain text rồi so sánh hash với hash.
#
# Tại sao có nó?
#   Gọi mỗi khi user login. Cách duy nhất kiểm tra password đúng không
#   mà không cần lưu plain text.
#
# Có thể bỏ không?
#   Không. Đây là bước bắt buộc trong flow login.
# ─────────────────────────────────────────────
def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


# ─────────────────────────────────────────────
# create_access_token
# ─────────────────────────────────────────────
# Nó là gì?
#   Tạo JWT (JSON Web Token) chứa user_id và thời gian hết hạn.
#   JWT là chuỗi được encode + ký bằng secret_key.
#   Ai có secret_key mới verify được token — đảm bảo không bị giả mạo.
#
#   Cấu trúc JWT = 3 phần ngăn cách bởi dấu chấm:
#   eyJhbGciOiJIUzI1NiJ9  ← Header (thuật toán)
#   .eyJzdWIiOiIxMjMifQ  ← Payload (data: user_id, expiry)
#   .signature             ← Chữ ký xác minh tính toàn vẹn
#
# Tại sao có nó?
#   Sau khi login thành công → server tạo token trả về client.
#   Client lưu token và gửi kèm mọi request sau → server biết đây là ai
#   mà KHÔNG cần lưu "session" nào trong server (stateless).
#
# Có thể thay thế không?
#   Có thể dùng session-based auth (lưu session trong Redis) nhưng JWT
#   tiện hơn khi scale vì không cần shared storage giữa nhiều server.
# ─────────────────────────────────────────────
def create_access_token(user_id: int) -> str:
    expire = datetime.now(UTC) + timedelta(minutes=settings.access_token_expire_minutes)
    payload = {"sub": str(user_id), "exp": expire}
    return jwt.encode(payload, settings.secret_key, algorithm=settings.algorithm)


# ─────────────────────────────────────────────
# decode_token
# ─────────────────────────────────────────────
# Nó là gì?
#   Giải mã JWT token → lấy user_id bên trong.
#   Tự động kiểm tra: token có bị giả mạo không? có hết hạn chưa?
#   Nếu invalid hoặc hết hạn → raise JWTError (middleware bắt lại → trả 401).
#
# Tại sao có nó?
#   Gọi trong middleware/auth.py mỗi khi có request đến protected endpoint.
#   Đây là bước "xác minh danh tính" — ai đang gọi API này?
#
# Có thể bỏ không?
#   Không. Bỏ đi nghĩa là bất kỳ ai cũng có thể gọi API mà không cần đăng nhập.
# ─────────────────────────────────────────────
def decode_token(token: str) -> int:
    payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
    return int(payload["sub"])
