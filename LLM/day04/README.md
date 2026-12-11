# Day 4 — Gọi LLM lần đầu (Ollama, không cần API key)

Tuần 2 — LLM fundamentals. Model chạy local: `qwen2.5:3b` qua Ollama.

Chuẩn bị:
```
ollama pull qwen2.5:3b          # đã cài
pip install -r requirements.txt  # thêm openai
python LLM/day04/lab.py
```

Ollama có **API tương thích OpenAI** ở `http://localhost:11434/v1` → dùng SDK `openai`.
Sau này đổi sang OpenAI/Groq/Gemini chỉ cần đổi `base_url` + `api_key`; Claude dùng SDK `anthropic` nhưng khái niệm y hệt.

| Khái niệm | Ý nghĩa |
|---|---|
| **messages** + role `system`/`user`/`assistant` | LLM không có trí nhớ: mỗi lần gọi phải gửi lại toàn bộ hội thoại |
| **token** | đơn vị model đọc/viết (~¾ từ tiếng Anh, tiếng Việt tốn hơn). Tính tiền + giới hạn theo token |
| **context window** | tổng token tối đa (input + output) 1 lần gọi |
| **temperature** | 0 = luôn chọn token xác suất cao nhất (ổn định); cao = sáng tạo, ngẫu nhiên |
| **max_tokens** + **finish_reason** | `stop` = trả lời xong; `length` = bị cắt vì hết max_tokens |
| **streaming** | nhận từng mảnh token ngay khi sinh → UX chat không phải chờ |
| **cost** | giá = input_tokens × giá_in + output_tokens × giá_out (output thường đắt gấp 4–5×) |

Lưu ý: chạy CPU nên mỗi call mất vài giây — bình thường.
