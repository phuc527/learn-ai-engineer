# Day 11 — Agent loop nhiều bước

Chạy: `python LLM/day11/lab.py`

**Agent = LLM + tools + vòng lặp.** Model tự lên kế hoạch, gọi tool, đọc kết quả, quyết định bước tiếp, cho tới khi xong.

```
task ─▶ [LLM quyết định] ─▶ có tool_calls? ──có──▶ chạy tool ─▶ thêm kết quả ─┐
              ▲                    │                                         │
              └────────────────────┼─────────────────────────────────────────┘
                                   └─không─▶ câu trả lời cuối
```

| Kiến thức | Ghi chú |
|---|---|
| `@tool` decorator | sinh JSON Schema tự động từ **type hints + docstring** (cách LangChain, Pydantic AI, MCP SDK làm) |
| `inspect.signature` | đọc tên + kiểu tham số của hàm lúc chạy |
| Trace / log từng bước | agent là hộp đen → **phải log** mọi tool call + kết quả để debug |
| `max_steps` | chốt an toàn chống vòng lặp vô hạn / đốt tiền |
| Tool có side-effect (`save_note`) | agent *làm* việc, không chỉ *trả lời* |

So với Day 10: Day 10 thường xong sau 1 tool call. Hôm nay task cần **4–5 bước nối tiếp**, kết quả bước trước là input bước sau.
