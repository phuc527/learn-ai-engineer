"""Day 10 — Function calling. Fix every TODO, then run: python LLM/day10/lab.py"""

import ast
import json
import operator
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # để import LLM/llm.py
from llm import MODEL, client  # noqa: E402

# ---------- Các hàm Python thật (tool) ----------
FAKE_WEATHER = {"hanoi": "22°C, drizzle", "ho chi minh city": "33°C, sunny", "da nang": "27°C, cloudy"}  # dữ liệu giả


def get_weather(city: str) -> str:
    return FAKE_WEATHER.get(city.strip().lower(), f"No weather data for {city}")


_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
        ast.Div: operator.truediv, ast.Pow: operator.pow, ast.USub: operator.neg}


def calculate(expression: str) -> str:
    """Máy tính an toàn: chỉ số + - * / ** và ngoặc. KHÔNG dùng eval() với input từ model."""
    def ev(node):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
            return _OPS[type(node.op)](ev(node.left), ev(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in _OPS:
            return _OPS[type(node.op)](ev(node.operand))
        raise ValueError("unsupported expression")
    return str(ev(ast.parse(expression, mode="eval").body))


# 1. Mô tả tool cho model (JSON Schema). Model đọc description để quyết định gọi tool nào.
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get the current weather for a city.",
            "parameters": {
                "type": "object",
                "properties": {"city": {"type": "string", "description": "City name, e.g. Hanoi"}},
                "required": ["city"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "Evaluate a math expression. Use for any arithmetic.",
            "parameters": {
                "type": "object",
                "properties": {"expression": {"type": "string", "description": "e.g. 12 * (3 + 4)"}},
                "required": ["expression"],
            },
        },
    },
]

# 2. Registry: tên tool -> hàm Python
REGISTRY = {"get_weather": get_weather, "calculate": calculate}


# 3. Chạy 1 tool từ lời gọi của model. KHÔNG crash: mọi lỗi -> trả chuỗi "Error: ..." cho model
def execute_tool(name: str, arguments: str) -> str:
    if name not in REGISTRY:
        return f"Error: unknown tool {name}"
    try:
        args = json.loads(arguments)
        return REGISTRY[name](**args)
    except Exception as e:
        return f"Error: {e}"


# 4. Vòng đầy đủ: hỏi -> model gọi tool -> chạy -> gửi kết quả -> câu trả lời cuối
SYSTEM = "You are a helpful assistant. Use tools when needed. Answer briefly."


def run(question: str, max_rounds: int = 5) -> tuple[str, list[str]]:
    """Trả (câu trả lời cuối, danh sách tên tool đã gọi)."""
    messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": question}]
    called = []
    for _ in range(max_rounds):
        resp = client.chat.completions.create(model=MODEL, messages=messages, tools=TOOLS, temperature=0)
        msg = resp.choices[0].message
        if not msg.tool_calls:
            return msg.content or "", called
        messages.append({
            "role": "assistant",
            "content": msg.content or "",
            "tool_calls": [{"id": tc.id, "type": "function",
                            "function": {"name": tc.function.name, "arguments": tc.function.arguments}}
                           for tc in msg.tool_calls],
        })
        for tc in msg.tool_calls:
            called.append(tc.function.name)
            result = execute_tool(tc.function.name, tc.function.arguments)
            messages.append({"role": "tool", "tool_call_id": tc.id, "content": result})
    return "Stopped: too many tool rounds", called


if __name__ == "__main__":
    print("Model:", MODEL)

    # tool Python chạy đúng (không cần model)
    assert calculate("12 * (3 + 4)") == "84"
    try:
        calculate("__import__('os').system('dir')")
        raise AssertionError("calculate phải chặn code lạ")
    except ValueError:
        pass

    # 1 + 2
    assert [t["function"]["name"] for t in TOOLS] == ["get_weather", "calculate"]
    assert set(REGISTRY) == {"get_weather", "calculate"}

    # 3
    assert execute_tool("get_weather", '{"city": "Hanoi"}') == "22°C, drizzle"
    assert execute_tool("calculate", '{"expression": "2**10"}') == "1024"
    assert execute_tool("send_email", "{}").startswith("Error: unknown tool")
    assert execute_tool("calculate", "{bad json").startswith("Error:")
    assert execute_tool("calculate", '{"expression": "1/0"}').startswith("Error:")

    # 4 (gọi model thật)
    ans, called = run("What's the weather in Hanoi right now?")
    print("4a.", called, "->", ans)
    assert called == ["get_weather"] and "22" in ans

    ans, called = run("What is 1234 * 5678? Use the calculator.")
    print("4b.", called, "->", ans)
    assert "calculate" in called and "7006652" in ans.replace(",", "").replace(".", "")

    ans, called = run("Hi! Who are you?")
    print("4c.", called, "->", ans)
    assert called == []  # không cần tool thì không gọi

    print("Day 10 done!")
