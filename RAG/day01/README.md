# Day 1 — Chunking + TF-IDF search (no libraries)

## Lý thuyết (20')
RAG = **Retrieve** đoạn liên quan → **Augment** prompt → **Generate**.
80% chất lượng RAG nằm ở retrieval. Hôm nay làm retrieval "cổ điển" để hiểu gốc trước khi dùng embeddings.
- **Chunking**: cắt tài liệu thành đoạn ~N từ, có overlap để không mất ý ở ranh giới.
- **TF-IDF**: từ xuất hiện nhiều trong chunk (TF) nhưng hiếm trong corpus (IDF) → quan trọng.
  `idf(t) = log(N / df(t))`, score = cosine(vec(query), vec(chunk)).

## Lab (60–90')
1. Mở `lab.py`, điền 4 hàm `TODO`.
2. `python lab.py` → mọi assert pass + in top-3 kết quả.
3. Thay `DOCS` bằng 3–5 file `.txt` thật của bạn (docs dự án, ghi chú...), hỏi 5 câu, ghi lại câu nào **sai** và vì sao.

## Câu hỏi tự trả lời (ghi vào NOTES.md)
- chunk_size 20 vs 100 ảnh hưởng gì?
- Hỏi "xe hơi" mà tài liệu viết "ô tô" → TF-IDF có tìm được? (→ lý do Day 3 học embeddings)
