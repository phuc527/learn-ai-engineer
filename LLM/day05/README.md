# Day 5 — Prompt engineering

Chạy: `python LLM/day05/lab.py` (Ollama đang chạy, hoặc có `GEMINI_API_KEY` trong `.env`).
Helper dùng chung: [`LLM/llm.py`](../llm.py) → `ask(messages)` trả về text.

| Kỹ thuật | Khi nào dùng |
|---|---|
| **System prompt rõ ràng**: vai trò + nhiệm vụ + định dạng output + ràng buộc | luôn luôn |
| **Giới hạn output** ("chỉ trả 1 từ trong: a, b, c") | phân loại, cần parse bằng code |
| **Few-shot** (cho 2–5 ví dụ input→output) | khi mô tả bằng lời khó hơn cho ví dụ; ép đúng format |
| **Delimiter** (`<document>...</document>`) | tách rõ dữ liệu khỏi lệnh, chống nhầm lẫn |
| **Chain-of-thought** ("suy nghĩ từng bước, cuối cùng ghi `Answer: X`") | toán, logic, nhiều bước |
| **JSON mode** + validate + retry với lỗi | structured output cho code xử lý tiếp |
| **Prompt injection** | dữ liệu người dùng chứa lệnh → model có thể nghe theo. Không có cách chặn 100% |

Model 3B local yếu: prompt kém → sai ngay. Đó là lợi thế khi học — bạn thấy rõ prompt tốt khác prompt tệ.
