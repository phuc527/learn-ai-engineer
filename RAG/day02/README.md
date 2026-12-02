# Day 2 — BM25 từ scratch

## Lý thuyết (20')
TF-IDF có 2 điểm yếu, và BM25 (thuật toán mặc định của Elasticsearch/OpenSearch) sửa cả hai:

1. **TF không bão hoà.** Một từ xuất hiện 10 lần được điểm gấp 10 lần, nên doc spam từ khoá sẽ thắng.
   BM25 dùng `f*(k1+1) / (f + k1*...)`: điểm tăng nhanh lúc đầu rồi chững lại, không bao giờ vượt `k1+1`.
2. **Không chuẩn hoá độ dài.** Doc dài tự nhiên chứa nhiều từ hơn nên dễ khớp hơn.
   BM25 phạt doc dài hơn mức trung bình qua `1 - b + b*dl/avgdl`.

```
score(q, d) = Σ_{t ∈ q}  idf(t) · f·(k1+1) / (f + k1·(1 − b + b·dl/avgdl))
idf(t)      = ln( (N − df + 0.5) / (df + 0.5) + 1 )
```

| Ký hiệu | Nghĩa |
|---|---|
| `f` | số lần term xuất hiện trong doc |
| `dl` | số từ của doc |
| `avgdl` | số từ trung bình của một doc |
| `N` | tổng số doc |
| `df` | số doc chứa term |
| `k1 ≈ 1.2–2` | mức bão hoà TF |
| `b ≈ 0.75` | mức phạt độ dài (`b=0` là không phạt) |

Ví dụ với `k1=1.5`, doc có độ dài trung bình: `f=1` cho phần TF = **1.0**, `f=10` cho **2.17** (không phải 10).

## Lab (60–90')
1. Điền 3 hàm `TODO` trong `lab.py`: `bm25_index`, `bm25_score`, `bm25_search`.
2. Chạy `python lab.py`. Hai assert đầu kiểm tra saturation và length norm. Sau đó lab in Hit@1 của BM25 so với TF-IDF (dùng `day01/lab.py` của bạn) trên 10 câu hỏi.
3. Cả hai đều 100% nghĩa là bộ câu hỏi đang quá dễ. Hãy **làm nó vỡ**:
   - Thêm vào `DOCS` một doc dài, lặp từ "coffee" nhiều lần, rồi hỏi "coffee". So sánh kết quả của TF-IDF và BM25.
   - Thêm 3 câu hỏi khó (từ đồng nghĩa, câu hỏi ngắn 1 từ). Ghi lại câu nào sai và vì sao.
4. Thử thay `k1` (0.5, 1.5, 3) và `b` (0, 0.75, 1), xem Hit@1 thay đổi thế nào.

## Câu hỏi tự trả lời (ghi vào NOTES.md)
- `b=0` và `b=1` khác nhau gì? Khi nào nên dùng `b` thấp (gợi ý: các doc dài ngắn như nhau)?
- Tại sao idf của BM25 có `+1` bên trong `ln`? (Thử tính với term xuất hiện trong hơn nửa số doc.)
- BM25 vẫn không hiểu "xe hơi" = "ô tô" → Day 3: embeddings.
