"""Day 2: BM25 from scratch + compare with Day 1 TF-IDF. Fill the TODOs, run `python lab.py`."""
import math
import re
import sys
from collections import Counter
from pathlib import Path

DOCS = {
    "rag.txt": "Retrieval augmented generation combines a retriever with a language model. "
    "The retriever finds relevant chunks and the model writes the answer using those chunks.",
    "python.txt": "Python is a programming language. Lists, dicts and sets are built in data structures. "
    "Python is popular for machine learning and data science.",
    "coffee.txt": "Espresso is brewed by forcing hot water through finely ground coffee. "
    "A latte adds steamed milk to espresso.",
    "vector.txt": "A vector database stores embeddings and finds the nearest neighbors of a query vector. "
    "Popular vector databases include Chroma, Qdrant and pgvector.",
    "tea.txt": "Green tea is steamed or pan fired to stop oxidation. Black tea is fully oxidized. "
    "Tea contains caffeine but usually less than coffee.",
    "bm25.txt": "BM25 is a ranking function used by search engines. It improves TF-IDF with term frequency "
    "saturation and document length normalization. Elasticsearch uses BM25 by default.",
}

# (câu hỏi, nguồn đúng) — golden set mini
QUESTIONS = [
    ("how does the retriever find chunks", "rag.txt"),
    ("milk espresso latte", "coffee.txt"),
    ("python data structures lists dicts", "python.txt"),
    ("nearest neighbors embeddings", "vector.txt"),
    ("which tea is fully oxidized", "tea.txt"),
    ("ranking function used by elasticsearch", "bm25.txt"),
    ("language model writes the answer", "rag.txt"),
    ("caffeine in tea vs coffee", "tea.txt"),
    ("qdrant chroma pgvector", "vector.txt"),
    ("machine learning language", "python.txt"),
]


def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def bm25_index(docs: list[str]) -> tuple[list[Counter], dict[str, int], float]:
    # TODO: return (term counts per doc, df map, avgdl)
    tfs = [Counter(tokenize(d)) for d in docs]  # mỗi doc -> {từ: số lần xuất hiện}
    df = Counter(w for tf in tfs for w in tf)  # duyệt KEY của từng tf -> mỗi doc chỉ đếm 1 lần/từ
    avgdl = sum(sum(tf.values()) for tf in tfs) / len(tfs)  # tổng số từ / số doc
    return tfs, dict(df), avgdl


def bm25_score(query: str, tf: Counter, df: dict[str, int], n: int, avgdl: float,
               k1: float = 1.5, b: float = 0.75) -> float:
    # TODO: sum over query terms: idf * f*(k1+1) / (f + k1*(1 - b + b*dl/avgdl))
    #       idf = ln((n - df + 0.5) / (df + 0.5) + 1), f = tf[term], dl = số từ của doc
    dl = sum(tf.values())  # độ dài doc này
    score = 0.0
    for w in tokenize(query):
        if w not in df:  # từ không có trong corpus -> bỏ qua (tránh KeyError)
            continue
        idf = math.log((n - df[w] + 0.5) / (df[w] + 0.5) + 1)  # từ hiếm -> idf cao
        f = tf[w]  # Counter trả 0 nếu doc không chứa từ -> đóng góp 0
        norm = 1 - b + b * dl / avgdl  # >1 nếu doc dài hơn trung bình -> bị phạt
        score += idf * f * (k1 + 1) / (f + k1 * norm)  # f lớn -> tiến dần tới idf*(k1+1), bão hoà
    return score


def bm25_search(query: str, docs: list[str], index, k: int = 3) -> list[tuple[float, str]]:
    # TODO: score every doc, return top-k (score, doc) best first
    tfs, df, avgdl = index  # unpack tuple từ bm25_index
    scored = [(bm25_score(query, tf, df, len(docs), avgdl), d) for tf, d in zip(tfs, docs)]
    return sorted(scored, key=lambda x: x[0], reverse=True)[:k]  # điểm cao trước, lấy k


def hit_at_1(search_fn) -> float:
    """% câu hỏi có kết quả top-1 đúng nguồn. In ra câu sai."""
    hits = 0
    for q, src in QUESTIONS:
        top = search_fn(q)
        if top == DOCS[src]:
            hits += 1
        else:
            got = next(s for s, t in DOCS.items() if t == top)
            print(f"   MISS {q!r}: muốn {src}, ra {got}")
    return hits / len(QUESTIONS)


if __name__ == "__main__":
    # 1) saturation: "rag" x10 KHÔNG được điểm gấp 10 lần "rag" x1 (TF-IDF thì gấp 10)
    docs = ["rag " + "x " * 9, "rag " * 10, "y " * 10]
    idx = bm25_index(docs)
    s1 = bm25_score("rag", idx[0][0], idx[1], 3, idx[2])
    s10 = bm25_score("rag", idx[0][1], idx[1], 3, idx[2])
    assert 1 < s10 / s1 < 2.5, (s1, s10)

    # 2) length norm: cùng tf, doc ngắn điểm cao hơn doc dài
    docs = ["rag a", "rag a b c d e f g h i j k"]
    idx = bm25_index(docs)
    assert bm25_score("rag", idx[0][0], idx[1], 2, idx[2]) > bm25_score("rag", idx[0][1], idx[1], 2, idx[2])

    # 3) đo: BM25 vs TF-IDF (Day 1 của bạn) trên 10 câu hỏi
    texts = list(DOCS.values())
    idx = bm25_index(texts)
    print("BM25:")
    bm25_acc = hit_at_1(lambda q: bm25_search(q, texts, idx, k=1)[0][1])

    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "day01"))
    import lab as day1

    vecs, idf = day1.build_index(texts)
    print("TF-IDF (day01):")
    tfidf_acc = hit_at_1(lambda q: day1.search(q, texts, vecs, idf, k=1)[0][1])

    print(f"Hit@1  BM25={bm25_acc:.0%}  TF-IDF={tfidf_acc:.0%}")
    print("Day 2 OK")
