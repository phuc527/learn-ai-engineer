# Day 7 — Structured outputs, xử lý lỗi, guardrails

Tuần 3 — Building AI apps. Chạy: `python LLM/day07/lab.py`

| Kiến thức | Vì sao |
|---|---|
| `response_format={"type": "json_schema", ...}` | **ép** model sinh đúng schema ngay khi sinh token (khác JSON mode Day 5 chỉ đảm bảo JSON hợp lệ) |
| `Model.model_json_schema()` | Pydantic tự sinh JSON Schema → 1 nguồn sự thật cho cả prompt lẫn validate |
| `Literal[...]`, `list[SubModel]`, `Optional` | schema lồng nhau, enum → model không bịa giá trị lạ |
| Exception của SDK (`APIConnectionError`, `RateLimitError`, `APIStatusError`) | lỗi mạng / 429 / 5xx → app không crash, báo lỗi tử tế |
| Input guardrail | che PII (email, SĐT) trước khi gửi ra API bên ngoài; chặn input quá dài |
| Output guardrail | không tin output: kiểm tra + fallback an toàn |

So sánh 3 mức "bắt model trả JSON":
1. Prompt "return JSON" → hay sai (Day 5)
2. JSON mode → đúng cú pháp, có thể sai schema (Day 5)
3. **Structured outputs (json_schema)** → đúng schema (hôm nay). Vẫn nên validate bằng Pydantic.
