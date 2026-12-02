"""Day 0: Python basics for AI engineering. Replace each `raise NotImplementedError`, run `python lab.py`."""
import asyncio
import json
from dataclasses import dataclass
from pathlib import Path


# --- Block 2: collections ---------------------------------------------------
def word_count(text: str) -> dict[str, int]:
    """'a b a' -> {'a': 2, 'b': 1}. Lowercase. Bonus: redo with collections.Counter."""
    raise NotImplementedError


def top_k(scores: dict[str, float], k: int) -> list[str]:
    """Keys with highest score, best first. Hint: sorted(..., key=..., reverse=True)."""
    raise NotImplementedError


def dot(a: list[float], b: list[float]) -> float:
    """Dot product in ONE line with zip + sum. (Embedding similarity = this.)"""
    raise NotImplementedError


# --- Block 3: functions -----------------------------------------------------
def build_prompt(question: str, contexts: list[str], max_ctx: int = 2) -> str:
    """Return:
    Context:
    [1] <ctx1>
    [2] <ctx2>
    Question: <question>
    Use only the first `max_ctx` contexts. Hint: enumerate(..., start=1), '\\n'.join.
    """
    raise NotImplementedError


# --- Block 4 + 5: files, json, errors ---------------------------------------
def save_and_load(data: dict, path: Path) -> dict:
    """Write data as JSON to path (utf-8), read it back, return it. Use `with`."""
    raise NotImplementedError


def parse_llm_json(raw: str) -> dict:
    """LLMs often wrap JSON in ```json ... ```. Strip fences, json.loads.
    On invalid JSON return {'error': 'invalid json'} instead of crashing."""
    raise NotImplementedError


# --- Block 6: dataclass -----------------------------------------------------
@dataclass
class Chunk:
    text: str
    source: str
    score: float = 0.0

    def cite(self) -> str:
        """Return f'({self.source}) {self.text[:20]}...'"""
        raise NotImplementedError


# --- Block 7: generator -----------------------------------------------------
def fake_stream(answer: str):
    """Yield answer word by word (each with a trailing space) — like LLM token streaming."""
    raise NotImplementedError


# --- Block 8: asyncio -------------------------------------------------------
async def fake_llm_call(q: str) -> str:
    await asyncio.sleep(0.5)  # pretend network latency
    return q.upper()


async def ask_all(questions: list[str]) -> list[str]:
    """Call fake_llm_call for all questions IN PARALLEL (asyncio.gather). 3 calls must take ~0.5s, not 1.5s."""
    raise NotImplementedError


# --- Block 9: HTTP (manual, needs internet + `pip install httpx`) -----------
def http_demo():
    """GET https://httpbin.org/json with httpx, print status_code and resp.json()['slideshow']['title']."""
    raise NotImplementedError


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
