# Day 3 — Embeddings + cosine (numpy)

## Setup (làm trước, ~5')
```powershell
cd C:\Users\PhucNguyen\Desktop\Learn\AI-Engineer
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install numpy sentence-transformers
```
Lần chạy đầu sẽ tải model `all-MiniLM-L6-v2` (~90MB), chạy trên CPU được.

## Lý thuyết (20')
TF-IDF và BM25 so **từ**: "car" ≠ "automobile". **Embedding** biến cả câu thành một vector số (ở đây 384 chiều), sao cho các câu **cùng nghĩa** có vector **gần nhau**.

```
"how do I maintain my car"           → [0.02, -0.11, ..., 0.07]  ┐ gần nhau
"An automobile needs oil changes..." → [0.03, -0.09, ..., 0.05]  ┘
"Espresso is brewed..."              → [-0.08, 0.14, ..., -0.01]   xa
```

**Cosine similarity** đo góc giữa 2 vector: 1 là cùng hướng (cùng nghĩa), 0 là không liên quan.
```
cos(a, b) = a·b / (|a|·|b|)
```
**Mẹo production:** normalize mọi vector về độ dài 1 **một lần**. Khi đó cosine chỉ còn là tích vô hướng, và với cả ma trận chỉ cần 1 phép nhân `doc_vecs @ q`. Vector DB (Day 5) cũng làm đúng như vậy.

| | BM25 | Embedding |
|---|---|---|
| Khớp | đúng từ | đúng nghĩa |
| Mạnh khi | mã lỗi, tên riêng, ID ("ERR_42", "pgvector") | đồng nghĩa, diễn đạt khác |
| Yếu khi | đồng nghĩa | từ hiếm hoặc từ chưa gặp khi train, số chính xác |

Mỗi bên mạnh ở chỗ khác nhau, nên Day 6 sẽ ghép cả hai (**hybrid search**).

## Lab (60–90')
1. Điền 3 hàm `TODO` trong `lab.py`: `cosine`, `normalize`, `top_k`.
2. Chạy `python lab.py`. Các assert kiểm tra phần toán, sau đó lab in Hit@1 của BM25 và Embedding trên 2 bộ câu hỏi:
   - **keyword** (bộ 10 câu của Day 2)
   - **semantic** (5 câu không trùng từ với doc)
3. Ghi bảng 2×2 vào NOTES.md và trả lời: phương pháp nào thắng ở bộ nào? Vì sao?
4. Thêm 2 câu hỏi khiến **embedding thua BM25** (gợi ý: hỏi đúng một tên riêng hiếm như "pgvector" hoặc một mã số).
5. Bonus: in `doc_vecs @ doc_vecs.T` (ma trận cosine giữa các doc). Cặp doc nào gần nhau nhất?

## Câu hỏi tự trả lời (ghi vào NOTES.md)
- Vì sao phải dùng **cùng một model** để embed câu hỏi và doc?
- Doc 10.000 từ embed thành 1 vector thì mất gì? (→ lý do vẫn cần chunking)
- Embed 1 triệu chunk và mỗi câu hỏi so với cả 1 triệu thì có chậm không? (→ Day 5: vector DB / ANN)
