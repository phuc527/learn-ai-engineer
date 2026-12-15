# AI Engineer Roadmap — 07/12/2026 → Tết (06/02/2027)

Khung chính theo video roadmap (4 stage + 2 route + getting hired), chi tiết theo map Vishwas/Scrimba và roadmap.sh/ai-engineer.
~9 tuần, 1–2h/ngày, mỗi ngày 1 `lab.py` chạy được (assert self-test). Model: Ollama local (`qwen2.5:3b`) hoặc Gemini free key.

> **AI engineer ≠ ML engineer**: AI engineer *dùng* model có sẵn để build sản phẩm; ML engineer *train* model.
> Video chia Stage 3 thành 2 route: **Software** (RAG, agents, tools — route chính của plan này) và **Data** (models, fine-tuning, open source — học phần cốt lõi ở tuần 7).

| Stage | Tuần | Ngày | Nội dung | Output | Trạng thái |
|---|---|---|---|---|---|
| **1. Python fundamentals** | 1 | 07–13/12 | comprehension, file/JSON, `requests`, `.env`, Pydantic, retry, async, `httpx`, JSONL, argparse | `PYTHON/day01–03` — CLI fetch API song song | ✅ |
| **2. How LLMs work + first API calls** | 2 | 14–20/12 | token, cost, temperature, streaming, history, prompt engineering (system, few-shot, CoT, JSON mode), injection | `LLM/day04–06` — chatbot CLI | ✅ |
| **3. Software route — Building apps** | 3 | 21–27/12 | structured outputs, error handling, guardrails, **FastAPI** + streaming SSE + web UI | Web chat app | 🔄 day07 ✅ |
| **3. Software route — Tools & Agents** | 4 | 28/12–03/01 | function calling, agent loop, multi-step, memory, **MCP** | Agent tự gọi 2–3 tool | |
| **3. Software route — RAG** | 5 | 04–10/01 | embeddings, cosine similarity, chunking, vector DB (Chroma), RAG + citation | Q&A trên tài liệu của bạn | |
| **3. Software route — RAG nâng cao** | 6 | 11–17/01 | hybrid search (BM25 + vector), rerank, agentic RAG, context engineering | RAG tốt hơn, đo được | |
| **3. Data route — Models & open source** | 7 | 18–24/01 | chọn model (size/cost/latency), Hugging Face, quantization, chạy local, khi nào fine-tune vs RAG vs prompt, **LoRA fine-tune nhỏ** (Colab GPU free) | So sánh base vs fine-tuned | |
| **4. Production, evals, deployment** | 8 | 25–31/01 | evals (golden set, LLM-as-judge), tracing/logging, caching, rate limit, cost control, Docker, deploy | App RAG/agent có eval + deploy public | |
| **Getting hired** | 9 | 01–06/02 | capstone hoàn thiện, README + demo video, GitHub portfolio, CV/LinkedIn, luyện câu hỏi phỏng vấn AI engineer | Portfolio + CV sẵn sàng apply | |

Cách học (theo video): đừng học hết rồi mới build — học mỗi phần *vừa đủ để build project*, project là thứ giúp được tuyển.

## Quy trình mỗi ngày
1. Đọc `README.md` của ngày (15')
2. Làm `lab.py` — chạy `python lab.py` tới khi hết lỗi `assert` (45–60')
3. Commit: `learn: day NN <chủ đề>`
