# Day 0 — Python basic cho AI Engineer (1 ngày, ~6h)

Không học Python "đủ hết". Chỉ học đúng những gì code AI dùng hằng ngày.

| Block | Thời gian | Chủ đề | Vì sao AI Engineer cần |
|---|---|---|---|
| 1 | 45' | venv, pip, chạy script, `print`/f-string, kiểu dữ liệu | Mọi project bắt đầu bằng `python -m venv .venv` |
| 2 | 60' | list, dict, set, slicing, comprehension, `sorted(key=)`, `zip`, `enumerate` | Chunks, vectors, top-k = list/dict |
| 3 | 45' | function, default args, type hints, `lambda` | Code RAG = pipeline các hàm nhỏ |
| 4 | 45' | file, `pathlib`, `json`, `with` | Đọc docs, lưu index, đọc JSON từ LLM |
| 5 | 45' | `try/except`, `raise` | API LLM hay lỗi: rate limit, JSON hỏng |
| 6 | 45' | `class`, `@dataclass` | `Chunk(text, source, score)`, Pydantic sau này |
| 7 | 30' | generator `yield` | Streaming token, đọc file lớn |
| 8 | 30' | `asyncio` cơ bản | Gọi nhiều request LLM song song |
| 9 | 30' | `httpx` gọi HTTP API | Mọi LLM API là HTTP + JSON |

## Cách học
1. Mỗi block: đọc nhanh 10' (docs.python.org/3/tutorial hoặc hỏi Claude "giải thích X kèm 3 ví dụ"), rồi làm bài tương ứng trong `lab.py`.
2. `python lab.py` → sửa đến khi in `Day 0 OK`. Lỗi nào gặp → ghi vào `NOTES.md`.
3. Bonus: viết lại `RAG/day01/lab.py` dùng `@dataclass Chunk` + đọc docs từ thư mục bằng `pathlib`.

## Setup (block 1)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install httpx
```
