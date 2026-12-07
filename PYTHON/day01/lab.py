"""Day 1 — Python basics for AI Engineer. Fix every TODO, then run: python lab.py"""

import json
import os
from dataclasses import dataclass, asdict
from pathlib import Path


# 1. Comprehension: bỏ chunk ngắn (< 20 ký tự sau khi strip), strip khoảng trắng
def clean_chunks(chunks: list[str]) -> list[str]:
    return chunks  # TODO: 1 dòng list comprehension


# 2. f-string: build prompt RAG
def build_prompt(question: str, contexts: list[str]) -> str:
    # TODO: trả về "Context:\n- a\n- b\n\nQuestion: <question>"
    return ""


# 3. Đọc response LLM (dict lồng nhau) an toàn
def get_text(response: dict) -> str:
    # TODO: lấy response["content"][0]["text"]; thiếu thì trả "" (không crash)
    return ""


# 4. JSON + try/except: LLM hay trả JSON hỏng
def parse_json(raw: str) -> dict | None:
    # TODO: json.loads, lỗi JSONDecodeError thì trả None
    return None


# 5. dataclass: kiểu dữ liệu Message
@dataclass
class Message:
    role: str
    content: str


def to_api_messages(msgs: list[Message]) -> list[dict]:
    return []  # TODO: dùng asdict


# 6. Generator: chia batch để gửi embeddings API
def batched(items: list, size: int):
    # TODO: yield từng list con độ dài <= size
    yield from ()


# 7. File: đọc tất cả .txt trong folder -> {tên file: nội dung}
def load_docs(folder: Path) -> dict[str, str]:
    return {}  # TODO: folder.glob("*.txt"), p.read_text(encoding="utf-8")


# 8. Env var: lấy API key, thiếu thì raise RuntimeError
def get_api_key(name: str = "ANTHROPIC_API_KEY") -> str:
    return ""  # TODO: os.environ.get


if __name__ == "__main__":
    assert clean_chunks(["  hi ", "  this is a long enough chunk  "]) == ["this is a long enough chunk"]
    assert build_prompt("Q?", ["a", "b"]) == "Context:\n- a\n- b\n\nQuestion: Q?"
    assert get_text({"content": [{"type": "text", "text": "hello"}]}) == "hello"
    assert get_text({}) == ""
    assert parse_json('{"ok": true}') == {"ok": True}
    assert parse_json("```json {bad") is None
    assert to_api_messages([Message("user", "hi")]) == [{"role": "user", "content": "hi"}]
    assert list(batched([1, 2, 3, 4, 5], 2)) == [[1, 2], [3, 4], [5]]

    tmp = Path(__file__).parent / "_docs"
    tmp.mkdir(exist_ok=True)
    (tmp / "a.txt").write_text("xin chào", encoding="utf-8")
    assert load_docs(tmp) == {"a.txt": "xin chào"}

    os.environ["DAY1_KEY"] = "sk-test"
    assert get_api_key("DAY1_KEY") == "sk-test"
    try:
        get_api_key("NOPE_KEY")
        raise AssertionError("phải raise RuntimeError")
    except RuntimeError:
        pass

    print("✅ Day 1 done!")
