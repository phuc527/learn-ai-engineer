"""Day 4 — First LLM calls with Ollama (OpenAI-compatible API). Fix every TODO, then run: python lab.py"""

import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()  # đọc .env ở thư mục gốc repo

if os.getenv("GEMINI_API_KEY"):
    # Gemini cũng có API tương thích OpenAI -> chỉ đổi base_url + key + model
    MODEL = os.getenv("GEMINI_MODEL", "gemini-flash-latest")
    client = OpenAI(
        base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
        api_key=os.environ["GEMINI_API_KEY"],
    )
else:
    MODEL = "qwen2.5:3b"
    # Ollama không cần key, nhưng SDK bắt buộc có giá trị -> điền bất kỳ
    client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")
print(f"Using {MODEL}")


# 1. Gọi LLM: gửi system + user message, trả về text
def chat(prompt: str, system: str = "You are a helpful assistant.", temperature: float = 0.0) -> str:
    resp = client.chat.completions.create(model=MODEL, temperature=temperature, messages=[
        {"role": "system", "content": system}, {"role": "user", "content": prompt}])
    return resp.choices[0].message.content


# 2. Token usage: trả về (input_tokens, output_tokens) của 1 lần gọi
def usage_of(prompt: str) -> tuple[int, int]:
    resp = client.chat.completions.create(model=MODEL, messages=[{"role": "user", "content": prompt}])
    return (resp.usage.prompt_tokens, resp.usage.completion_tokens)


# 3. Tính tiền: giá tính theo 1 triệu token (USD)
def cost_usd(input_tokens: int, output_tokens: int, price_in: float, price_out: float) -> float:
    return (input_tokens * price_in + output_tokens * price_out) / 1_000_000


# 4. max_tokens: giới hạn output, trả về (text, finish_reason)
def short_answer(prompt: str, max_tokens: int) -> tuple[str, str]:
    resp = client.chat.completions.create(model=MODEL, max_tokens=max_tokens, messages=[{"role": "user", "content": prompt}])
    return (resp.choices[0].message.content, resp.choices[0].finish_reason)


# 5. Streaming: yield từng mảnh text
def stream(prompt: str):
    resp = client.chat.completions.create(model=MODEL, stream=True, messages=[{"role": "user", "content": prompt}])
    for chunk in resp:
        delta = chunk.choices[0].delta.content
        if delta:
            yield delta


# 6. Hội thoại nhiều lượt: tự lưu history
class Chat:
    def __init__(self, system: str):
        self.messages = [{"role": "system", "content": system}]

    def send(self, text: str) -> str:
        self.messages.append({"role": "user", "content": text})
        resp = client.chat.completions.create(model=MODEL, messages=self.messages, temperature=0)
        reply = resp.choices[0].message.content
        self.messages.append({"role": "assistant", "content": reply})
        return reply


if __name__ == "__main__":
    # 1
    out = chat("What is 2 + 3? Reply with only the number.")
    print("1.", out)
    assert "5" in out

    # 2
    tin, tout = usage_of("Say hi")
    print("2. tokens in/out:", tin, tout)
    assert tin > 0 and tout > 0

    # 3: 1M input + 1M output, giá $3 / $15 (giá Claude Sonnet)
    assert cost_usd(1_000_000, 1_000_000, 3, 15) == 18
    assert round(cost_usd(2_000, 500, 3, 15), 4) == 0.0135

    # 4
    text, reason = short_answer("Write a long essay about Vietnam.", max_tokens=5)
    print("4.", repr(text), reason)
    assert reason == "length"

    # 1 + temperature: temperature=0 -> 2 lần gọi giống nhau
    a = chat("Name one fruit. One word.", temperature=0)
    b = chat("Name one fruit. One word.", temperature=0)
    print("temp0:", a, "|", b)
    assert a == b

    # 5
    pieces = list(stream("Count from 1 to 5."))
    print("5. chunks:", len(pieces), "".join(pieces)[:60])
    assert len(pieces) > 1

    # 6: model "nhớ" tên nhờ history
    c = Chat("You are a friendly assistant. Answer briefly.")
    c.send("Hi, my name is Phuc.")
    reply = c.send("What is my name?")
    print("6.", reply)
    assert "phuc" in reply.lower()
    assert [m["role"] for m in c.messages] == ["system", "user", "assistant", "user", "assistant"]

    print("Day 4 done!")
