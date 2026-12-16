# Day 10 — Function calling (tool use)

Tuần 4 — Tools & Agents. Chạy: `python LLM/day10/lab.py`

LLM **không tự chạy code**. Nó chỉ *đề nghị* gọi hàm; code của bạn chạy hàm rồi gửi kết quả lại:

```
1. Bạn gửi: messages + danh sách tools (tên, mô tả, JSON schema tham số)
2. Model trả: tool_calls = [{name: "get_weather", arguments: '{"city": "Hanoi"}'}]   (finish_reason = "tool_calls")
3. Code bạn:  chạy get_weather("Hanoi") -> "22°C, mưa phùn"
4. Bạn gửi lại: messages + assistant(tool_calls) + {"role": "tool", "tool_call_id": ..., "content": "22°C..."}
5. Model trả: câu trả lời cuối cho người dùng ("Hà Nội đang 22°C, có mưa phùn")
```

| Kiến thức | Ghi chú |
|---|---|
| Tool definition | `name` + **`description` (model đọc cái này để quyết định gọi)** + `parameters` (JSON Schema) |
| `tool_calls[i].function.arguments` | là **chuỗi JSON** → phải `json.loads`, và có thể sai → validate |
| role `tool` + `tool_call_id` | gắn kết quả đúng với lời gọi (1 lượt có thể gọi nhiều tool) |
| Registry `{name: function}` | dispatch theo tên, tên lạ → báo lỗi cho model thay vì crash |
| Lỗi trong tool | trả lỗi dạng text cho model → model tự xử lý / hỏi lại |
| **Không `eval()`** | input từ model = input không tin cậy |

Claude (`anthropic` SDK) cùng khái niệm, khác tên: `tools=[{name, description, input_schema}]`, response có block `tool_use`, gửi lại block `tool_result`.
