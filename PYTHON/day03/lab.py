"""Day 3 — httpx async, Semaphore, JSONL, logging, argparse.
Fix every TODO, then run: python lab.py   (self-test)
Real CLI:                  python lab.py --users 1 2 3 --out summary.json
"""

import argparse
import asyncio
import json
import logging
import sys
from pathlib import Path

import httpx

API = "https://jsonplaceholder.typicode.com"
log = logging.getLogger("day3")


# 1. httpx async: GET /todos?userId=<id> bằng client dùng chung, trả list[dict]
async def fetch_user_todos(client: httpx.AsyncClient, user_id: int) -> list[dict]:
    r = await client.get("/todos", params={"userId": user_id})
    r.raise_for_status()
    log.info("fetched user %s", user_id)
    return r.json()


# 2. Semaphore: chạy song song nhưng tối đa `limit` task cùng lúc
async def gather_limited(coros, limit: int) -> list:
    sem = asyncio.Semaphore(limit)

    async def run(coro):
        async with sem:
            return await coro

    return await asyncio.gather(*(run(c) for c in coros))


# 3. Lấy todos của nhiều user song song (tối đa 3 cùng lúc), gộp thành 1 list
async def fetch_many(user_ids: list[int]) -> list[dict]:
    async with httpx.AsyncClient(base_url=API, timeout=10) as client:
        results = await gather_limited([fetch_user_todos(client, u) for u in user_ids], 3)
    return [t for r in results for t in r]


# 4. JSONL: mỗi dòng 1 JSON object
def write_jsonl(path: Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


# 5. Thống kê: {userId: {"total": n, "done": số completed}}
def summarize(todos: list[dict]) -> dict[int, dict[str, int]]:
    out = {}
    for t in todos:
        s = out.setdefault(t["userId"], {"total": 0, "done": 0})
        s["total"] += 1
        s["done"] += t["completed"]
    return out


# 6. CLI: parse --users (nhiều số) và --out (đường dẫn, mặc định "summary.json")
def parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Fetch todos & summarize")
    p.add_argument("--users", type=int, nargs="+", required=True)
    p.add_argument("--out", type=Path, default=Path("summary.json"))
    return p.parse_args(argv)


def main(argv: list[str]) -> dict:
    args = parse_args(argv)
    todos = asyncio.run(fetch_many(args.users))
    write_jsonl(args.out.with_suffix(".jsonl"), todos)
    summary = summarize(todos)
    args.out.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    log.info("saved %d todos, summary -> %s", len(todos), args.out)
    return summary


def self_test() -> None:
    tmp = Path(__file__).parent / "_docs"
    tmp.mkdir(exist_ok=True)

    # 2: không bao giờ quá 2 task chạy cùng lúc
    state = {"now": 0, "max": 0}

    async def job(i):
        state["now"] += 1
        state["max"] = max(state["max"], state["now"])
        await asyncio.sleep(0.05)
        state["now"] -= 1
        return i

    assert asyncio.run(gather_limited([job(i) for i in range(6)], 2)) == list(range(6))
    assert state["max"] == 2, f"chạy cùng lúc {state['max']} task, phải là 2"

    # 4
    rows = [{"q": "xin chào", "a": 1}, {"q": "bye", "a": 2}]
    write_jsonl(tmp / "t.jsonl", rows)
    assert read_jsonl(tmp / "t.jsonl") == rows
    assert "xin chào" in (tmp / "t.jsonl").read_text(encoding="utf-8")  # ensure_ascii=False

    # 5
    sample = [{"userId": 1, "completed": True}, {"userId": 1, "completed": False}, {"userId": 2, "completed": True}]
    assert summarize(sample) == {1: {"total": 2, "done": 1}, 2: {"total": 1, "done": 1}}

    # 6
    a = parse_args(["--users", "1", "2"])
    assert a.users == [1, 2] and a.out == Path("summary.json")

    # 1 + 3 + end-to-end (cần internet)
    summary = main(["--users", "1", "2", "3", "--out", str(tmp / "summary.json")])
    assert set(summary) == {1, 2, 3} and all(s["total"] == 20 for s in summary.values())
    assert len(read_jsonl(tmp / "summary.jsonl")) == 60

    print("Day 3 done!")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    if len(sys.argv) > 1:
        print(json.dumps(main(sys.argv[1:]), indent=2))
    else:
        self_test()
