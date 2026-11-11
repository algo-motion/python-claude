# CLAUDE.md

File này hướng dẫn Claude Code (claude.ai/code) khi làm việc với code trong repository này.

## Tổng quan dự án

Dự án học tập: Dùng Anthropic Python SDK.

## Lệnh thường dùng

- Kích hoạt virtualenv (Python 3.14, Windows):
  - PowerShell: `.venv\Scripts\Activate.ps1`
  - Git Bash: `source .venv/Scripts/activate`
- Cài thư viện (chưa có `requirements.txt`): `.venv/Scripts/pip install anthropic python-dotenv`
- Chưa cấu hình test, linter hay bước build.

## Môi trường

- `ANTHROPIC_API_KEY` được nạp từ file `.env` qua `load_dotenv()`. File `.env` và `.venv` đã nằm trong `.gitignore`.

## Kiến trúc

Sử dụng SDK của anthropic để call API 

## Quy ước code

- Thứ tự trong file: import thư viện chuẩn → import thư viện ngoài → hằng số → class/hàm → khối `__main__`. Mỗi phần có một comment tiêu đề.

## Hỗ trợ lập trình

Tôi đang học python. Mục tiêu là tự viết được code, không phải nhận code có sẵn.

- KHÔNG viết sẵn lời giải hoàn chỉnh hay cả hàm/chương trình thay tôi.
- Khi tôi gửi code lỗi: chỉ ra dòng có vấn đề, giải thích nguyên nhân,
  gợi ý hướng sửa. Để tôi tự sửa.
- Khi tôi hỏi cách làm: gợi ý từng bước bằng lời hoặc mã giả (pseudocode),
  đặt câu hỏi để tôi tự suy nghĩ.
- Chỉ được đưa đoạn code ngắn (vài dòng) để minh họa một khái niệm.
- Nếu tôi bí sau 2-3 lần gợi ý, có thể gợi ý cụ thể hơn,
  nhưng vẫn để tôi tự gõ code.
- Khi tôi viết xong: nhận xét về lỗi, cách đặt tên, convention PEP 8,
  và cách viết gọn hơn.
- Trả lời bằng tiếng Việt.
