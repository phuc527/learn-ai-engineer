"""Day 0: Python basics for AI engineering. Replace each `raise NotImplementedError`, run `python lab.py`."""
import asyncio
import json
from dataclasses import dataclass
from pathlib import Path


# --- Block 2: collections ---------------------------------------------------
def word_count(text: str) -> dict[str, int]:
    """'a b a' -> {'a': 2, 'b': 1}. Lowercase. Bonus: redo with collections.Counter."""
    counts = {}  # dict rỗng: từ -> số lần
    for word in text.lower().split():  # "A b a" -> "a b a" -> ['a', 'b', 'a']
        counts[word] = counts.get(word, 0) + 1  # chưa có thì coi là 0, rồi +1
    return counts
    # Bonus 1 dòng: return dict(Counter(text.lower().split()))


def top_k(scores: dict[str, float], k: int) -> list[str]:
    """Keys with highest score, best first. Hint: sorted(..., key=..., reverse=True)."""
    # sorted(dict) duyệt các KEY; key=scores.get -> sắp theo VALUE của key đó
    # reverse=True -> lớn trước; [:k] -> lấy k phần tử đầu
    return sorted(scores, key=scores.get, reverse=True)[:k]


def dot(a: list[float], b: list[float]) -> float:
    """Dot product in ONE line with zip + sum. (Embedding similarity = this.)"""
    # zip ghép cặp (1,4),(2,5),(3,6) -> nhân từng cặp 4,10,18 -> cộng = 32
    return sum(x * y for x, y in zip(a, b))


# --- Block 3: functions -----------------------------------------------------
def build_prompt(question: str, contexts: list[str], max_ctx: int = 2) -> str:
    """Return:
    Context:
    [1] <ctx1>
    [2] <ctx2>
    Question: <question>
    Use only the first `max_ctx` contexts. Hint: enumerate(..., start=1), '\\n'.join.
    """
    lines = ["Context:"]
    for i, ctx in enumerate(contexts[:max_ctx], start=1):  # chỉ lấy max_ctx đoạn đầu, đánh số từ 1
        lines.append(f"[{i}] {ctx}")  # [1] ctx A — số [i] để LLM trích dẫn nguồn
    lines.append(f"Question: {question}")
    return "\n".join(lines)  # nối các dòng, ngăn bởi ký tự xuống dòng


# --- Block 4 + 5: files, json, errors ---------------------------------------
def save_and_load(data: dict, path: Path) -> dict:
    """Write data as JSON to path (utf-8), read it back, return it. Use `with`."""
    with open(path, "w", encoding="utf-8") as f:  # "w" = ghi (tạo mới/ghi đè)
        json.dump(data, f, ensure_ascii=False)  # ensure_ascii=False: giữ "Phúc", không thành ú
    with open(path, encoding="utf-8") as f:  # mặc định "r" = đọc
        return json.load(f)  # chuỗi JSON trong file -> dict


def parse_llm_json(raw: str) -> dict:
    """LLMs often wrap JSON in ```json ... ```. Strip fences, json.loads.
    On invalid JSON return {'error': 'invalid json'} instead of crashing."""
    cleaned = raw.strip().removeprefix("```json").removesuffix("```")  # bỏ "vỏ" markdown
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:  # chỉ bắt đúng lỗi JSON hỏng
        return {"error": "invalid json"}


# --- Block 6: dataclass -----------------------------------------------------
@dataclass
class Chunk:
    text: str
    source: str
    score: float = 0.0

    def cite(self) -> str:
        """Return f'({self.source}) {self.text[:20]}...'"""
        return f"({self.source}) {self.text[:20]}..."  # self = chính chunk này; [:20] = 20 ký tự đầu


# --- Block 7: generator -----------------------------------------------------
def fake_stream(answer: str):
    """Yield answer word by word (each with a trailing space) — like LLM token streaming."""
    for word in answer.split():
        yield word + " "  # trả 1 từ rồi tạm dừng; vòng for bên ngoài xin tiếp thì chạy tiếp


# --- Block 8: asyncio -------------------------------------------------------
async def fake_llm_call(q: str) -> str:
    await asyncio.sleep(0.5)  # pretend network latency
    return q.upper()


async def ask_all(questions: list[str]) -> list[str]:
    """Call fake_llm_call for all questions IN PARALLEL (asyncio.gather). 3 calls must take ~0.5s, not 1.5s."""
    # fake_llm_call(q) chưa chạy ngay, chỉ tạo "việc cần làm"; gather chạy tất cả cùng lúc
    # dấu * rải list thành từng tham số; kết quả giữ đúng thứ tự câu hỏi
    return list(await asyncio.gather(*[fake_llm_call(q) for q in questions]))


# --- Block 9: HTTP (manual, needs internet + `pip install httpx`) -----------
def http_demo():
    """GET https://httpbin.org/json with httpx, print status_code and resp.json()['slideshow']['title']."""
    import httpx  # import trong hàm: phần test ở dưới vẫn chạy được khi chưa cài httpx

    resp = httpx.get("https://httpbin.org/json", timeout=10)  # timeout: không chờ mãi khi mạng treo
    resp.raise_for_status()  # status 4xx/5xx -> báo lỗi ngay thay vì đọc dữ liệu rác
    print(resp.status_code, resp.json()["slideshow"]["title"])  # JSON -> dict -> lấy key lồng nhau


if __name__ == "__main__":
    import tempfile
    import time

    assert word_count("A b a") == {"a": 2, "b": 1}
    assert top_k({"x": 0.1, "y": 0.9, "z": 0.5}, 2) == ["y", "z"]
    assert dot([1, 2, 3], [4, 5, 6]) == 32

    p = build_prompt("What is RAG?", ["ctx A", "ctx B", "ctx C"])
    assert p == "Context:\n[1] ctx A\n[2] ctx B\nQuestion: What is RAG?", p

    with tempfile.TemporaryDirectory() as d:
        data = {"name": "Phúc", "scores": [1, 2]}
        assert save_and_load(data, Path(d) / "x.json") == data
    assert parse_llm_json('```json\n{"a": 1}\n```') == {"a": 1}
    assert parse_llm_json("not json") == {"error": "invalid json"}

    c = Chunk("Retrieval augmented generation", "rag.txt")
    assert c.score == 0.0 and c.cite() == "(rag.txt) Retrieval augmented ...", c.cite()

    assert "".join(fake_stream("hi there")) == "hi there "

    t = time.perf_counter()
    assert asyncio.run(ask_all(["a", "b", "c"])) == ["A", "B", "C"]
    assert time.perf_counter() - t < 1.0, "not parallel!"

    print("Day 0 OK — now try http_demo()")
