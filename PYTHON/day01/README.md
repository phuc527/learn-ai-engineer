# Day 1 — Python mà AI Engineer dùng hằng ngày

Chạy: `python lab.py`. Sửa xong mỗi `TODO` thì `assert` tương ứng sẽ pass.

| Kiến thức | Dùng ở đâu trong AI |
|---|---|
| list/dict comprehension | lọc/biến đổi documents, chunks |
| f-string | build prompt |
| `dict` + `.get()` | đọc response JSON từ LLM API |
| `json.loads/dumps` | structured output, lưu dataset |
| `pathlib` + đọc file | đọc tài liệu cho RAG |
| type hints + `dataclass` | định nghĩa Message, Chunk... |
| `try/except` | LLM trả JSON hỏng, API timeout |
| generator (`yield`) | streaming token, chia batch |
| `os.environ` | API key (không hard-code!) |

Bonus: tạo venv `python -m venv .venv` rồi `.venv\Scripts\activate`.
