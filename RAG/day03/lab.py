"""Day 3: embeddings + cosine search with numpy, compare with BM25 (Day 2).
Setup:  pip install numpy sentence-transformers   (lần đầu tải model ~90MB)
Fill the TODOs, run `python lab.py`."""
import importlib.util
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def load_lab(day: str):
    """Import RAG/<day>/lab.py (2 file cùng tên lab.py nên không `import lab` được)."""
    spec = importlib.util.spec_from_file_location(f"{day}_lab", HERE.parent / day / "lab.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


day2 = load_lab("day02")
DOCS = dict(day2.DOCS)
DOCS["car.txt"] = "An automobile needs regular oil changes and tire rotation to stay reliable on the road."

# Câu hỏi KHÔNG trùng từ với doc -> BM25 bó tay, embeddings phải thắng
SEMANTIC_QUESTIONS = [
    ("how do I maintain my car", "car.txt"),
    ("which drink has milk foam", "coffee.txt"),
    ("store vectors for similarity lookup", "vector.txt"),
    ("search engine scoring formula", "bm25.txt"),
    ("beverage made from leaves", "tea.txt"),
]


def cosine(a: np.ndarray, b: np.ndarray) -> float:
    # TODO: a·b / (|a| * |b|). Hint: np.dot, np.linalg.norm
    # np.dot = sum(x*y) như dot() Day 0; norm = độ dài vector = sqrt(sum(x^2))
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


def normalize(m: np.ndarray) -> np.ndarray:
    # TODO: chia mỗi HÀNG cho độ dài của nó -> mọi vector dài 1.
    # Hint: np.linalg.norm(m, axis=1, keepdims=True)
    # axis=1: tính độ dài theo từng HÀNG -> shape (n,); keepdims -> (n, 1) để chia broadcast từng hàng
    return m / np.linalg.norm(m, axis=1, keepdims=True)


def top_k(query_vec: np.ndarray, doc_vecs: np.ndarray, k: int = 3) -> list[tuple[float, int]]:
    # TODO: doc_vecs đã normalize, query_vec đã normalize -> cosine = doc_vecs @ query_vec
    # trả [(score, index)] cao nhất trước. Hint: np.argsort(-scores)[:k]
    scores = doc_vecs @ query_vec  # (n_doc, d) @ (d,) -> (n_doc,): cosine với MỌI doc trong 1 phép
    best = np.argsort(-scores)[:k]  # argsort tăng dần -> đổi dấu để lớn trước; trả về INDEX
    return [(float(scores[i]), int(i)) for i in best]  # float/int: đổi kiểu numpy -> Python thường


def hit_at_1(questions, search_fn) -> float:
    names = list(DOCS)
    hits = 0
    for q, src in questions:
        got = names[search_fn(q)]
        hits += got == src
        if got != src:
            print(f"   MISS {q!r}: muốn {src}, ra {got}")
    return hits / len(questions)


if __name__ == "__main__":
    # 1) toán cơ bản
    assert abs(cosine(np.array([1.0, 0]), np.array([0, 1.0]))) < 1e-9  # vuông góc = 0
    assert abs(cosine(np.array([1.0, 2]), np.array([2.0, 4])) - 1) < 1e-9  # cùng hướng = 1
    m = normalize(np.array([[3.0, 4], [0, 2]]))
    assert np.allclose(np.linalg.norm(m, axis=1), 1)
    assert top_k(np.array([1.0, 0]), np.array([[0, 1.0], [1.0, 0], [0.6, 0.8]]), 2)[0][1] == 1

    # 2) embed thật
    from sentence_transformers import SentenceTransformer

    model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")  # 384 chiều, chạy CPU OK
    texts = list(DOCS.values())
    doc_vecs = normalize(model.encode(texts))
    print("shape:", doc_vecs.shape)  # (số doc, 384)

    def emb_search(q: str) -> int:
        return top_k(normalize(model.encode([q]))[0], doc_vecs, 1)[0][1]

    idx = day2.bm25_index(texts)

    def bm25_search(q: str) -> int:
        return texts.index(day2.bm25_search(q, texts, idx, k=1)[0][1])

    # 3) đo: 2 bộ câu hỏi x 2 phương pháp
    for name, qs in [("keyword (day2)", day2.QUESTIONS), ("semantic (day3)", SEMANTIC_QUESTIONS)]:
        print(f"[{name}] BM25:")
        b = hit_at_1(qs, bm25_search)
        print(f"[{name}] Embedding:")
        e = hit_at_1(qs, emb_search)
        print(f"[{name}] Hit@1  BM25={b:.0%}  Embedding={e:.0%}")
    print("Day 3 OK")
