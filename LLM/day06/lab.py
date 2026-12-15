"""Day 6 — CLI chatbot (week 2 mini project).
Self-test: python LLM/day06/lab.py --test      Chat: python LLM/day06/lab.py
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # để import LLM/llm.py
from llm import MODEL, client  # noqa: E402

# Giá tham khảo ($ / 1M token). Ollama thực tế miễn phí — dùng để tập tính toán.
PRICE_IN, PRICE_OUT = 0.30, 2.50


# 1. Cắt history: giữ message system (đầu) + `max_messages` message cuối
def trim_history(messages: list[dict], max_messages: int) -> list[dict]:
    return messages[:1] + messages[1:][-max_messages:]


class ChatBot:
    def __init__(self, system: str, max_messages: int = 10):
        self.system = system
        self.max_messages = max_messages
        self.messages = [{"role": "system", "content": system}]
        self.tokens_in = 0
        self.tokens_out = 0

    # 2. Tổng chi phí ($) theo token đã dùng
    def cost(self) -> float:
        return (self.tokens_in * PRICE_IN + self.tokens_out * PRICE_OUT) / 1_000_000

    # 3. Streaming 1 câu trả lời: yield từng mảnh, cuối cùng lưu reply + cộng token
    def stream_reply(self, user_text: str):
        self.messages.append({"role": "user", "content": user_text})
        self.messages = trim_history(self.messages, self.max_messages)
        resp = client.chat.completions.create(
            model=MODEL,
            messages=self.messages,
            stream=True,
            stream_options={"include_usage": True},  # chunk cuối có usage
        )
        parts = []
        for chunk in resp:
            if chunk.usage:
                self.tokens_in += chunk.usage.prompt_tokens
                self.tokens_out += chunk.usage.completion_tokens
            if chunk.choices and chunk.choices[0].delta.content:
                piece = chunk.choices[0].delta.content
                parts.append(piece)
                yield piece
        self.messages.append({"role": "assistant", "content": "".join(parts)})

    # 4. Lưu / nạp hội thoại ra file JSON
    def save(self, path: Path) -> None:
        path.write_text(json.dumps(self.messages, ensure_ascii=False, indent=2), encoding="utf-8")

    def load(self, path: Path) -> None:
        self.messages = json.loads(path.read_text(encoding="utf-8"))

    # 5. Xử lý lệnh "/..." -> trả về text để in, hoặc None nếu không phải lệnh. "/exit" -> raise SystemExit
    def handle_command(self, line: str) -> str | None:
        if not line.startswith("/"):
            return None
        cmd, _, arg = line.partition(" ")
        if cmd == "/reset":
            self.messages = self.messages[:1]
            return "History cleared."
        if cmd == "/cost":
            return f"tokens in={self.tokens_in} out={self.tokens_out} cost=${self.cost():.6f}"
        if cmd == "/save":
            self.save(Path(arg))
            return f"Saved to {arg}"
        if cmd == "/load":
            self.load(Path(arg))
            return f"Loaded {len(self.messages)} messages"
        if cmd == "/exit":
            raise SystemExit
        return f"Unknown command: {cmd}"


def chat_loop(bot: ChatBot) -> None:
    print(f"Model: {MODEL}. Commands: /reset /cost /save f /load f /exit")
    while True:
        try:
            line = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not line:
            continue
        out = bot.handle_command(line)
        if out is not None:
            print(out)
            continue
        print("Bot: ", end="", flush=True)
        for piece in bot.stream_reply(line):
            print(piece, end="", flush=True)
        print()


def self_test() -> None:
    tmp = Path(__file__).parent / "_docs"
    tmp.mkdir(exist_ok=True)

    # 1
    msgs = [{"role": "system", "content": "S"}] + [{"role": "user", "content": str(i)} for i in range(6)]
    t = trim_history(msgs, 3)
    assert [m["content"] for m in t] == ["S", "3", "4", "5"]
    assert trim_history(msgs[:2], 3) == msgs[:2]

    bot = ChatBot("You are a friendly assistant. Answer in one short sentence.", max_messages=6)

    # 2
    bot.tokens_in, bot.tokens_out = 1_000_000, 1_000_000
    assert round(bot.cost(), 2) == 2.80
    bot.tokens_in = bot.tokens_out = 0

    # 3 (gọi model thật)
    reply = "".join(bot.stream_reply("Hi, my name is Phuc."))
    print("3.", reply)
    assert reply and bot.messages[-1] == {"role": "assistant", "content": reply}
    assert bot.tokens_in > 0 and bot.tokens_out > 0, "chưa đọc chunk.usage"

    # 5 + 4
    assert bot.handle_command("hello") is None
    print("5.", bot.handle_command("/cost"))
    assert "tokens in=" in bot.handle_command("/cost")
    f = tmp / "chat.json"
    assert bot.handle_command(f"/save {f}") == f"Saved to {f}"
    saved = json.loads(f.read_text(encoding="utf-8"))
    assert saved == bot.messages and len(saved) == 3
    assert bot.handle_command("/reset") == "History cleared."
    assert len(bot.messages) == 1
    assert bot.handle_command(f"/load {f}") == "Loaded 3 messages"
    assert "/nope" in bot.handle_command("/nope")
    try:
        bot.handle_command("/exit")
        raise AssertionError("/exit phải raise SystemExit")
    except SystemExit:
        pass

    # nhớ tên sau khi /load
    reply = "".join(bot.stream_reply("What is my name?"))
    print("load+memory:", reply)
    assert "phuc" in reply.lower()

    print("Day 6 done!")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="CLI chatbot")
    p.add_argument("--system", default="You are a helpful assistant. Answer concisely.")
    p.add_argument("--max-turns", type=int, default=10, help="số message giữ lại (không tính system)")
    p.add_argument("--test", action="store_true", help="chạy self-test")
    args = p.parse_args()
    if args.test:
        self_test()
    else:
        chat_loop(ChatBot(args.system, args.max_turns))
