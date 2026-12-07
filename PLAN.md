# AI Engineer Roadmap — 07/12/2026 → Tết (06/02/2027)

Theo thứ tự trong video "AI Engineer Roadmap 2027" (Vishwas / Scrimba, tổng hợp từ 100+ job posting):
LLM fundamentals → Building AI apps → Agents → Context & retrieval → Production.
~9 tuần, 1–2h/ngày, mỗi ngày 1 `lab.py` chạy được. Cuối mỗi tuần có 1 mini project.

> **AI engineer ≠ ML engineer**: AI engineer *dùng* model có sẵn qua API để build sản phẩm; ML engineer *train* model. Vì vậy không cần học sâu toán/training — tập trung build app.

| Tuần | Ngày | Nhánh | Nội dung | Output cuối tuần |
|---|---|---|---|---|
| 1 | 07–13/12 | **Nền tảng Python** | comprehension, functions, file/JSON, venv, `requests`, `.env`, async, type hints, Pydantic | CLI gọi API ngoài, parse JSON |
| 2 | 14–20/12 | **1. LLM fundamentals** | token, context window, temperature, model choice, cost/latency, hallucination, prompt engineering (system prompt, few-shot, CoT) | Script so sánh output/cost giữa các model |
| 3 | 21–27/12 | **2. Building AI apps** | gọi API (Claude/OpenAI), streaming, chat history, structured output (JSON schema), error/retry, guardrails | Chatbot CLI + extractor text → JSON |
| 4 | 28/12–03/01 | **2. Building AI apps** | backend FastAPI + UI đơn giản, SDK (Anthropic SDK, Vercel AI SDK), multimodal (ảnh) | Web chat app có streaming |
| 5 | 04–10/01 | **3. Agents** | tool/function calling, agent loop, MCP, memory, multi-step, agentic coding (Claude Code) | Agent tự gọi 2–3 tool |
| 6 | 11–17/01 | **4. Context & retrieval** | embeddings, cosine similarity, chunking, vector DB (Chroma/pgvector), context engineering | Semantic search trên notes |
| 7 | 18–24/01 | **4. Context & retrieval** | RAG đầy đủ, hybrid search (BM25 + vector), rerank, citation, agentic RAG | Q&A trên tài liệu PDF |
| 8 | 25–31/01 | **5. Production** | evals (golden set, LLM-as-judge), observability/tracing, caching, rate limit, cost control, security (prompt injection), Docker, deploy | App tuần 7 có eval + deploy |
| 9 | 01–06/02 | **Next steps** | capstone: ghép agent + RAG + production thành 1 sản phẩm, README, demo | Repo portfolio public |

Cách dùng map (theo video): đừng học hết rồi mới build — học từng nhánh *vừa đủ để build project*, gặp chỗ hổng thì quay lại map.

Tham khảo: map gốc tại vishwas.dev/notes (link trong video), roadmap.sh/ai-engineer.

## Quy trình mỗi ngày
1. Đọc `README.md` của ngày (15')
2. Làm `lab.py` — chạy `python lab.py` tới khi hết lỗi `assert` (45–60')
3. Commit: `learn: day NN <chủ đề>`
