# Day 8 — FastAPI: biến LLM thành web API + web chat

```
pip install -r requirements.txt          # thêm fastapi, uvicorn
python LLM/day08/lab.py --test           # self-test bằng TestClient (không cần mở server)
python LLM/day08/lab.py                  # chạy server → mở http://localhost:8000
```
Docs API tự sinh: http://localhost:8000/docs

| Endpoint | Làm gì | Kiến thức |
|---|---|---|
| `GET /health` | kiểm tra server sống | route cơ bản, trả dict → JSON |
| `POST /triage` | phân loại ticket (Day 7) | **request/response model Pydantic** → tự validate, tự 422, tự docs |
| `POST /chat` | chat có streaming | **`StreamingResponse` + SSE** (`data: ...\n\n`) |
| `GET /` | trang chat HTML | `FileResponse` |

**SSE (Server-Sent Events)**: mỗi sự kiện là `data: <json>\n\n`, kết thúc bằng `data: [DONE]`. ChatGPT, Claude, Gemini API đều stream theo kiểu này.

Server **stateless**: frontend giữ history và gửi cả mảng `messages` mỗi lần (giống API LLM thật).
