"""Day 2 — HTTP API, .env, Pydantic, retry, async. Fix every TODO, then run: python lab.py"""

import asyncio
import os
import time
from pathlib import Path

import requests
from dotenv import load_dotenv
from pydantic import BaseModel, Field, ValidationError

API = "https://jsonplaceholder.typicode.com"


# 1. Pydantic model: schema cho 1 todo
class Todo(BaseModel):
    id: int
    title: str
    completed: bool = False
    userId: int = Field(ge=1)


# 2. requests: GET /todos?userId=<user_id>, trả về list[Todo]
def fetch_todos(user_id: int) -> list[Todo]:
    resp = requests.get(f"{API}/todos", params={"userId": user_id}, timeout=10)
    resp.raise_for_status()
    return [Todo.model_validate(item) for item in resp.json()]


# 3. Parse output LLM bằng Pydantic: sai schema thì trả None
class Sentiment(BaseModel):
    label: str
    score: float = Field(ge=0, le=1)


def parse_sentiment(raw: str) -> Sentiment | None:
    try:
        return Sentiment.model_validate_json(raw)
    except ValidationError:
        return None


# 4. Retry với exponential backoff: thử tối đa `attempts` lần, chờ base_delay * 2**i giữa các lần
def with_retry(fn, attempts: int = 3, base_delay: float = 0.01):
    for i in range(attempts):
        try:
            return fn()
        except Exception:
            if i == attempts - 1:
                raise  # hết lượt -> ném lại lỗi gốc
            time.sleep(base_delay * 2**i)  # 0.01, 0.02, 0.04...


# 5. .env: load file .env rồi đọc key
def read_key_from_env_file(env_path: Path, name: str) -> str | None:
    load_dotenv(env_path, override=True)
    return os.getenv(name)


# 6. async: chạy nhiều "LLM call" song song
async def fake_llm_call(prompt: str) -> str:
    await asyncio.sleep(0.5)  # giả lập mạng chậm
    return prompt.upper()


async def run_all(prompts: list[str]) -> list[str]:
    return list(await asyncio.gather(*(fake_llm_call(p) for p in prompts)))


if __name__ == "__main__":
    # 1
    assert Todo(id=1, title="x", userId=1).completed is False
    try:
        Todo(id=1, title="x", userId=0)
        raise AssertionError("userId=0 phải bị từ chối")
    except ValidationError:
        pass

    # 2 (cần internet)
    todos = fetch_todos(1)
    assert len(todos) == 20 and all(isinstance(t, Todo) and t.userId == 1 for t in todos)

    # 3
    assert parse_sentiment('{"label": "positive", "score": 0.9}') == Sentiment(label="positive", score=0.9)
    assert parse_sentiment('{"label": "positive", "score": 1.5}') is None  # score > 1
    assert parse_sentiment("not json") is None

    # 4
    calls = {"n": 0}

    def flaky():
        calls["n"] += 1
        if calls["n"] < 3:
            raise ConnectionError("429 rate limited")
        return "ok"

    assert with_retry(flaky) == "ok" and calls["n"] == 3
    try:
        with_retry(lambda: 1 / 0, attempts=2)
        raise AssertionError("phải raise khi hết lượt retry")
    except ZeroDivisionError:
        pass

    # 5
    env = Path(__file__).parent / "_docs" / ".env"
    env.parent.mkdir(exist_ok=True)
    env.write_text("DAY2_KEY=sk-from-dotenv\n", encoding="utf-8")
    assert read_key_from_env_file(env, "DAY2_KEY") == "sk-from-dotenv"

    # 6
    start = time.perf_counter()
    assert asyncio.run(run_all(["a", "b", "c", "d"])) == ["A", "B", "C", "D"]
    assert time.perf_counter() - start < 1, "chạy tuần tự mất 2s — dùng gather để song song"

    print("Day 2 done!")
