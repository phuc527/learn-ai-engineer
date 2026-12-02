# AI Engineer — 01/12/2026 → Tết (06/02/2027) · 68 ngày

Nhịp mỗi ngày (~1.5–2h): **20' lý thuyết → 60–90' lab → 10' ghi `NOTES.md`** (học gì, bug gì, số đo gì).
Quy tắc: mỗi lab phải có **số đo** (recall, latency, cost…) — không đo = chưa xong.
Chủ nhật = ôn + refactor + viết blog ngắn (không lab mới).

**Day 0 — Python basic:** [PYTHON/day00/](PYTHON/day00/README.md)

## Phase 1 — RAG từ gốc (D1–14) · `RAG/`
| Day | Chủ đề | Lab |
|---|---|---|
| 1 | Chunking + lexical search | Tự viết chunker + TF-IDF search, không thư viện |
| 2 | BM25 | Cài BM25 từ scratch, so với TF-IDF trên 10 câu hỏi |
| 3 | Embeddings | `sentence-transformers`, cosine bằng numpy |
| 4 | Golden set + metrics | 30 Q/A, tính Recall@k, MRR |
| 5 | Vector DB | Chroma/Qdrant local, metadata filter |
| 6 | Hybrid search | BM25 + vector, Reciprocal Rank Fusion |
| 7 | CN: ôn | So sánh D1–6 bằng bảng số |
| 8 | Generation | Gọi Claude API, prompt có context + citation |
| 9 | Reranking | Cross-encoder rerank top-20 → top-5 |
| 10 | Chunking nâng cao | Size/overlap sweep, semantic chunking — đo Recall |
| 11 | Parse PDF/HTML | Bảng, header, ảnh → text sạch |
| 12 | Eval generation | LLM-as-judge: faithfulness, answer relevance |
| 13 | Mini project | RAG trên docs công ty/tài liệu thật của bạn |
| 14 | CN: ôn | Viết post "RAG từ 0" |

## Phase 2 — Advanced RAG (D15–28)
Query rewriting · HyDE · multi-query · contextual retrieval · parent-child chunks · metadata/self-query · conversation memory · prompt caching · GraphRAG cơ bản · eval regression trong CI · **Project: RAG chatbot có UI (Streamlit) + eval dashboard**.

## Phase 3 — LLM App Engineering (D29–42)
Prompt engineering có đo · structured output (JSON schema/Pydantic) · tool use · agent loop tự viết · MCP server · Claude Agent SDK · multi-agent · **Project: agent tra cứu + thao tác API thật**.

## Phase 4 — Production (D43–56)
FastAPI + streaming · async/batch · caching · observability (traces, Langfuse) · guardrails & prompt injection · cost/latency tối ưu · Docker deploy · **Project: deploy RAG agent lên cloud**.

## Phase 5 — Capstone + mở rộng (D57–68)
Fine-tune nhỏ (LoRA embedding/reranker) · local LLM (Ollama) · capstone portfolio · README + demo video · buffer cho ngày lễ (24–25/12, 1/1).

Mỗi ngày: `RAG/dayNN/` (Phase 1–2), sau đó `AGENT/`, `PROD/`, `CAPSTONE/`.
