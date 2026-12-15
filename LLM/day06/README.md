# Day 6 — Mini project tuần 2: Chatbot CLI

Ghép Day 4 + Day 5 thành 1 tool dùng được thật:
streaming, lịch sử hội thoại, cắt bớt history, đếm token + chi phí, lệnh `/...`, lưu/nạp hội thoại.

```
python LLM/day06/lab.py --test                 # self-test (làm TODO tới khi pass)
python LLM/day06/lab.py                        # chat thật
python LLM/day06/lab.py --system "Bạn là giáo viên Python, trả lời ngắn bằng tiếng Việt." --max-turns 6
```

Lệnh trong chat: `/reset` `/cost` `/save file.json` `/load file.json` `/exit`

| Phần | Vì sao |
|---|---|
| `trim_history` | history dài → tốn token + vượt context window. Cách đơn giản nhất: giữ system + N tin nhắn cuối |
| `stream_options={"include_usage": True}` | khi streaming, usage chỉ có ở chunk cuối nếu bật option này |
| tracking cost | biết mỗi cuộc chat tốn bao nhiêu trước khi lên production |
| save/load JSON | hội thoại = list dict → lưu/khôi phục dễ dàng (ChatGPT "history" cũng vậy) |
