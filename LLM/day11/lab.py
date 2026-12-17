"""Day 11 — Multi-step agent loop. Fix every TODO, then run: python LLM/day11/lab.py"""

import inspect
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # để import LLM/llm.py
from llm import MODEL, client  # noqa: E402

TOOLS: list[dict] = []
REGISTRY: dict = {}
PY_TO_JSON = {str: "string", int: "integer", float: "number", bool: "boolean"}


# 1. Decorator @tool: tự sinh tool definition từ chữ ký hàm + docstring, đăng ký vào TOOLS/REGISTRY
def tool(fn):
    params = inspect.signature(fn).parameters
    properties = {name: {"type": PY_TO_JSON[p.annotation]} for name, p in params.items()}
    required = [name for name, p in params.items() if p.default is inspect.Parameter.empty]
    TOOLS.append({
        "type": "function",
        "function": {
            "name": fn.__name__,
            "description": inspect.getdoc(fn) or "",
            "parameters": {"type": "object", "properties": properties, "required": required},
        },
    })
    REGISTRY[fn.__name__] = fn
    return fn


# ---------- Tools (dữ liệu giả) ----------
TEMPS = {"hanoi": 18, "ho chi minh city": 33, "da nang": 26, "hue": 21}
NOTES: list[str] = []


@tool
def get_temperature(city: str) -> str:
    """Get the current temperature in Celsius for one city."""
    t = TEMPS.get(city.strip().lower())
    return f"{t}" if t is not None else f"Unknown city: {city}"


@tool
def subtract(a: float, b: float) -> str:
    """Return a - b. Use for any subtraction."""
    return str(a - b)


@tool
def save_note(text: str) -> str:
    """Save a short note for the user."""
    NOTES.append(text)
    return "saved"


# 2. Agent: chạy vòng lặp, ghi trace từng bước
@dataclass
class Step:
    tool: str
    args: dict
    result: str


@dataclass
class Agent:
    system: str = ("You are an agent. Solve the task step by step using tools. "
                   "Call only ONE tool per step and wait for its result before the next call: "
                   "never pass placeholders, only real values from earlier results. "
                   "Never guess numbers: always use tools. When done, answer briefly.")
    max_steps: int = 8
    trace: list[Step] = field(default_factory=list)

    def call_tool(self, name: str, arguments: str) -> tuple[dict, str]:
        """Chạy tool an toàn (Day 10). Trả (args đã parse, kết quả dạng text)."""
        try:
            args = json.loads(arguments or "{}")
        except json.JSONDecodeError as e:
            return {}, f"Error: bad JSON arguments ({e})"
        if name not in REGISTRY:
            return args, f"Error: unknown tool {name}"
        try:
            return args, str(REGISTRY[name](**args))
        except Exception as e:
            return args, f"Error: {e}"

    def run(self, task: str) -> str:
        messages = [{"role": "system", "content": self.system}, {"role": "user", "content": task}]
        for step in range(self.max_steps):
            resp = client.chat.completions.create(model=MODEL, messages=messages, tools=TOOLS, temperature=0)
            msg = resp.choices[0].message
            if not msg.tool_calls:
                return msg.content or ""
            messages.append({
                "role": "assistant",
                "content": msg.content or "",
                "tool_calls": [{"id": tc.id, "type": "function",
                                "function": {"name": tc.function.name, "arguments": tc.function.arguments}}
                               for tc in msg.tool_calls],
            })
            for i, tc in enumerate(msg.tool_calls):
                if i == 0:
                    args, result = self.call_tool(tc.function.name, tc.function.arguments)
                    self.trace.append(Step(tc.function.name, args, result))
                    print(f"  step {step + 1}: {tc.function.name}({args}) -> {result}")
                else:
                    result = "Skipped: only one tool call per step. Call it again with real values."
                messages.append({"role": "tool", "tool_call_id": tc.id, "content": result})
        return "Stopped: reached max_steps"


if __name__ == "__main__":
    print("Model:", MODEL)

    # 1: schema sinh tự động
    sub = next(t["function"] for t in TOOLS if t["function"]["name"] == "subtract")
    assert sub["parameters"]["properties"] == {"a": {"type": "number"}, "b": {"type": "number"}}
    assert sub["parameters"]["required"] == ["a", "b"]
    assert sub["description"] == "Return a - b. Use for any subtraction."
    assert set(REGISTRY) == {"get_temperature", "subtract", "save_note"}

    # 2: task nhiều bước
    agent = Agent()
    task = ("Find the temperature in Hanoi and in Ho Chi Minh City, compute how many degrees hotter "
            "Ho Chi Minh City is, then save a note with the result.")
    answer = agent.run(task)
    print("answer:", answer)
    print("notes:", NOTES)
    tools_used = [s.tool for s in agent.trace]
    print("tools used:", tools_used)
    # Chấm KẾT QUẢ (lấy đủ dữ liệu thật + ghi chú đúng), không chấm đường đi: model có thể tự trừ thay vì gọi subtract
    fetched = {s.args.get("city", "").lower() for s in agent.trace if s.tool == "get_temperature"}
    assert {"hanoi", "ho chi minh city"} <= fetched, tools_used
    assert len(agent.trace) <= agent.max_steps
    assert NOTES and "15" in NOTES[-1], "ghi chú phải có kết quả đúng (33 - 18 = 15)"

    # 3: chốt an toàn max_steps
    looping = Agent(max_steps=1)
    out = looping.run("Get the temperature in Hue, then in Da Nang, then subtract them.")
    assert out == "Stopped: reached max_steps" and len(looping.trace) >= 1

    print("Day 11 done!")
