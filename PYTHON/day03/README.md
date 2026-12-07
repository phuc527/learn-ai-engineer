# Day 3 — Async HTTP, giới hạn song song, JSONL, CLI (mini project tuần 1)

Cài thêm: `pip install -r requirements.txt` (thêm `httpx`).
Chạy test: `python lab.py`. Chạy CLI thật: `python lab.py --users 1 2 3 --out summary.json`

| Kiến thức | Dùng ở đâu trong AI |
|---|---|
| `httpx.AsyncClient` | HTTP async (`requests` không hỗ trợ async). SDK Anthropic/OpenAI dùng httpx bên dưới |
| `asyncio.Semaphore` | giới hạn số request LLM chạy cùng lúc → tránh 429 |
| JSONL (1 JSON/dòng) | format chuẩn cho dataset, eval set, batch API, fine-tuning |
| `logging` | log thay `print`: có level, thời gian, tắt/bật được |
| `argparse` | biến script thành CLI tool có tham số |

Mini project: CLI lấy todos của nhiều user song song → lưu JSONL → in + lưu thống kê.
