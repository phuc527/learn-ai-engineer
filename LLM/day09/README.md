# Day 9 — Multimodal (đọc ảnh) + mini project: web quét hoá đơn

```
ollama pull qwen2.5vl:3b                  # model local đọc được ảnh (~3.2GB). Gemini thì không cần
pip install -r requirements.txt           # thêm python-multipart, pillow
python LLM/day09/make_samples.py          # tạo ảnh mẫu vào LLM/day09/samples/
python LLM/day09/lab.py --test            # self-test
python LLM/day09/lab.py                   # web app → http://localhost:8000
```

Ảnh mẫu (dữ liệu giả, tự vẽ bằng Pillow → biết trước đáp án):
- `receipt_food.png` — Bách Hoá Xanh, 3 món, tổng 97.000đ
- `receipt_tech.png` — Thế Giới Di Động, 2 món, tổng 1.190.000đ
- `shapes.png` — hình tròn đỏ + hình vuông xanh

| Kiến thức | Ghi chú |
|---|---|
| Message `content` là **list các phần** (`text`, `image_url`) | 1 message có thể chứa nhiều ảnh + chữ |
| Ảnh gửi dạng **data URL base64** hoặc URL public | base64 làm request to ~33% |
| Ảnh cũng **tốn token** | ~vài trăm–1.500 token/ảnh tuỳ kích thước → resize trước khi gửi |
| Vision + structured output | OCR + hiểu cấu trúc trong 1 call (thay cho OCR truyền thống + regex) |
| `UploadFile` (FastAPI) | nhận file multipart; kiểm tra loại + kích thước → 415 / 413 |

So sánh SDK (cùng khái niệm, khác cú pháp):

| | `openai` (OpenAI/Gemini/Ollama) | `anthropic` (Claude) |
|---|---|---|
| system prompt | message `role: "system"` | tham số `system=` riêng |
| ảnh | `{"type": "image_url", "image_url": {"url": data_url}}` | `{"type": "image", "source": {"type": "base64", "media_type": ..., "data": ...}}` |
| text trả về | `resp.choices[0].message.content` | `resp.content[0].text` |
| lý do dừng | `finish_reason` (`stop`/`length`) | `stop_reason` (`end_turn`/`max_tokens`) |
| `max_tokens` | tuỳ chọn | **bắt buộc** |
