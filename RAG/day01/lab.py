"""Day 1: chunking + TF-IDF retrieval, stdlib only. Fill the TODOs, run `python lab.py`."""
import math
import re
from collections import Counter

DOCS = {
    "rag.txt": "Retrieval augmented generation combines a retriever with a language model. "
    "The retriever finds relevant chunks and the model writes the answer using those chunks.",
    "python.txt": "Python is a programming language. Lists, dicts and sets are built in data structures. "
    "Python is popular for machine learning and data science.",
    "coffee.txt": "Espresso is brewed by forcing hot water through finely ground coffee. "
    "A latte adds steamed milk to espresso.",
}


def tokenize(text: str) -> list[str]:
    # TODO: lowercase, keep only [a-z0-9] words
    text = re.sub(r"[^a-z0-9]", " ", text.lower())
    return [word for word in text.split() if word]


def chunk(text: str, size: int = 12, overlap: int = 4) -> list[str]:
    # TODO: split into word windows of `size`, each starting `size - overlap` after the previous
    words = tokenize(text)
    return [" ".join(words[i:i+size]) for i in range(0, len(words), size - overlap) if words[i:i+size]]


def build_index(chunks: list[str]) -> tuple[list[dict[str, float]], dict[str, float]]:
    # TODO: return (tfidf vector per chunk, idf map). tf = count/len, idf = log(N/df)
    N = len(chunks)
    df = Counter()
    for chunk in chunks:
        for word in tokenize(chunk):
            df[word] += 1
    idf = {word: math.log(N / df[word]) for word in df}

    vectors = []
    for chunk in chunks:
        words = tokenize(chunk)
        tf = Counter(words)
        vector = {word: tf[word] / len(words) * idf[word] for word in tf}
        vectors.append(vector)

    return vectors, idf


def search(query: str, chunks, vectors, idf, k: int = 3) -> list[tuple[float, str]]:
    # TODO: vectorize query with same idf, cosine vs each chunk, return top-k (score, chunk)
    query_vector = {word: tf / len(tokenize(query)) * idf[word] for word, tf in Counter(tokenize(query)).items() if word in idf}
    similarities = [(sum(query_vector.get(word, 0) * vector.get(word, 0) for word in query_vector), chunk) for chunk, vector in zip(chunks, vectors)]
    return sorted(similarities, key=lambda x: x[0], reverse=True)[:k]


if __name__ == "__main__":
    assert tokenize("Hello, RAG-World 2!") == ["hello", "rag", "world", "2"]
    c = chunk(" ".join(str(i) for i in range(20)), size=10, overlap=5)
    assert c[0].split()[0] == "0" and c[1].split()[0] == "5", c

    chunks = [ch for text in DOCS.values() for ch in chunk(text)]
    vectors, idf = build_index(chunks)
    top = search("how does the retriever find chunks", chunks, vectors, idf)
    assert "retriever" in top[0][1], top
    assert "espresso" in search("milk espresso", chunks, vectors, idf)[0][1].lower()
    for score, text in top:
        print(f"{score:.3f}  {text}")
    print("Day 1 OK")
