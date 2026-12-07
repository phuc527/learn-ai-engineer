# Day 2 — Gọi API, .env, Pydantic, retry, async

Cài thư viện (1 lần, ở thư mục gốc repo):
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```
Chạy: `python lab.py` (cần internet cho bài 2).

| Kiến thức | Dùng ở đâu trong AI |
|---|---|
| `requests.get/post`, `timeout`, `raise_for_status` | gọi mọi HTTP API (LLM, embeddings, vector DB) |
| Pydantic `BaseModel` | validate response API, structured output của LLM |
| `model_validate_json` + `ValidationError` | LLM trả JSON sai schema → bắt lỗi, retry |
| retry + exponential backoff | API LLM hay trả 429 (rate limit) / 529 (overloaded) |
| `python-dotenv` | đọc API key từ `.env` |
| `asyncio.gather` | gọi nhiều request LLM song song → nhanh hơn N lần |

API dùng để tập: https://jsonplaceholder.typicode.com/todos (miễn phí, không cần key).
