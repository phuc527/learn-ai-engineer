# Day 0 — Python basic cho AI Engineer (1 ngày, ~6h)

Mục tiêu: chưa biết gì → đọc hiểu & tự viết được code RAG/LLM đơn giản.
Không học Python "đủ hết", chỉ học những gì code AI dùng hằng ngày.

**Cách học mỗi block:** đọc giải thích → **gõ lại từng ví dụ** (đừng copy-paste) → đổi thử vài giá trị xem kết quả → làm bài tương ứng trong `lab.py`.

| Block | Thời gian | Chủ đề | Bài trong `lab.py` |
|---|---|---|---|
| 1 | 45' | Cài đặt, chạy code, biến, kiểu dữ liệu, `if`, `for` | — |
| 2 | 60' | list, dict, comprehension, sorted, zip | `word_count`, `top_k`, `dot` |
| 3 | 45' | Hàm (function) | `build_prompt` |
| 4 | 30' | File + JSON | `save_and_load` |
| 5 | 30' | Xử lý lỗi | `parse_llm_json` |
| 6 | 45' | Class + dataclass | `Chunk.cite` |
| 7 | 30' | Generator | `fake_stream` |
| 8 | 30' | Async | `ask_all` |
| 9 | 30' | Gọi HTTP API | `http_demo` |

---

## Block 1 — Chạy Python, biến, kiểu dữ liệu, if, for (45')

### 1.1 Chạy code
Có 2 cách:
```powershell
python              # mở chế độ gõ thử (REPL), có dấu >>> . Gõ exit() để thoát
python lab.py       # chạy cả file
```
👉 Khi học, mở REPL để thử từng dòng cho nhanh.

### 1.2 Môi trường ảo (venv) — làm 1 lần mỗi project
Mỗi project có "hộp" thư viện riêng, tránh xung đột phiên bản.
```powershell
python -m venv .venv              # tạo hộp tên .venv
.\.venv\Scripts\Activate.ps1      # vào hộp (đầu dòng lệnh hiện (.venv))
pip install httpx                 # cài thư viện vào hộp
```
Lỗi "running scripts is disabled" → chạy 1 lần: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.

### 1.3 Biến và kiểu dữ liệu
Biến = cái tên gắn vào một giá trị. Không cần khai báo kiểu.
```python
name = "RAG"          # str   — chuỗi chữ, trong dấu " hoặc '
k = 3                 # int   — số nguyên
score = 0.87          # float — số thực
is_ok = True          # bool  — True / False
nothing = None        # None  — "không có gì"

print(type(score))    # <class 'float'>
```

### 1.4 In ra màn hình với f-string
Thêm `f` trước chuỗi, đặt biến trong `{}`:
```python
print(f"Model {name} lấy top {k}, score = {score:.1f}")
# Model RAG lấy top 3, score = 0.9     (:.1f = làm tròn 1 chữ số thập phân)
```

### 1.5 Phép toán & chuỗi
```python
7 / 2    # 3.5   chia thường
7 // 2   # 3     chia lấy nguyên
7 % 2    # 1     chia lấy dư
2 ** 3   # 8     lũy thừa

s = "Hello World"
s.lower()          # 'hello world'
s.split()          # ['Hello', 'World']   — tách theo khoảng trắng
len(s)             # 11
"World" in s       # True
s[0], s[-1]        # ('H', 'd')  — vị trí bắt đầu từ 0, -1 là cuối
s[:5]              # 'Hello'      — cắt chuỗi (slicing)
```

### 1.6 if / for / while — **thụt lề 4 dấu cách là bắt buộc**
Python dùng thụt lề thay cho `{}`. Sai thụt lề = lỗi.
```python
score = 0.75
if score > 0.8:
    print("rất liên quan")
elif score > 0.5:
    print("hơi liên quan")      # ← chạy dòng này
else:
    print("bỏ qua")

for word in ["rag", "llm", "agent"]:
    print(word.upper())

for i in range(3):              # range(3) = 0, 1, 2
    print(i)
```

✅ **Tự kiểm tra:** in ra các số từ 1 đến 10, số chẵn in thêm chữ "chẵn".

---

## Block 2 — list & dict: dữ liệu của AI (60')

Trong RAG: danh sách chunk = **list**, vector = **list số**, bảng điểm = **dict**.

### 2.1 list — danh sách có thứ tự
```python
chunks = ["đoạn A", "đoạn B"]
chunks.append("đoạn C")     # thêm vào cuối
chunks[0]                   # 'đoạn A'
chunks[-1]                  # 'đoạn C'
chunks[:2]                  # ['đoạn A', 'đoạn B']  — 2 phần tử đầu (top-k!)
len(chunks)                 # 3
```

### 2.2 dict — bảng tra cứu key → value
```python
scores = {"doc1": 0.9, "doc2": 0.3}
scores["doc3"] = 0.7               # thêm/sửa
scores["doc1"]                     # 0.9
scores.get("docX", 0)              # 0 — key không có thì trả mặc định, không lỗi
for key, value in scores.items():  # duyệt cả key và value
    print(key, value)
```

### 2.3 Đếm từ — mẫu code cực hay gặp
```python
counts = {}
for w in "a b a".split():
    counts[w] = counts.get(w, 0) + 1
print(counts)     # {'a': 2, 'b': 1}

from collections import Counter     # cách ngắn bằng thư viện chuẩn
Counter("a b a".split())            # Counter({'a': 2, 'b': 1})
```

### 2.4 Comprehension — tạo list/dict trong 1 dòng
```python
nums = [1, 2, 3, 4]
squares = [n * n for n in nums]               # [1, 4, 9, 16]
evens   = [n for n in nums if n % 2 == 0]     # [2, 4]
lengths = {w: len(w) for w in ["rag", "llm"]} # {'rag': 3, 'llm': 3}
```
Đọc là: "lấy `n*n` **với mỗi** `n` **trong** `nums`".

### 2.5 sorted — sắp xếp (lấy top-k)
```python
sorted([3, 1, 2])                          # [1, 2, 3]
sorted([3, 1, 2], reverse=True)            # [3, 2, 1]

docs = {"a": 0.2, "b": 0.9, "c": 0.5}
sorted(docs, key=docs.get, reverse=True)   # ['b', 'c', 'a'] — sắp key theo value
```
`key=` = "sắp theo tiêu chí nào". Ở đây: theo điểm của từng key.

### 2.6 zip & enumerate
```python
names = ["a", "b"]; vals = [1, 2]
for n, v in zip(names, vals):      # ghép cặp: ('a',1), ('b',2)
    print(n, v)

for i, n in enumerate(names, start=1):   # kèm số thứ tự: 1 a, 2 b
    print(i, n)

sum([1, 2, 3])                     # 6
```
💡 Tích vô hướng 2 vector (cách đo độ giống của embedding) = nhân từng cặp rồi cộng → `zip` + `sum`.

➡️ **Làm bài:** `word_count`, `top_k`, `dot`.

---

## Block 3 — Hàm (function) (45')

Hàm = đóng gói 1 việc để dùng lại. Code RAG = nhiều hàm nhỏ nối nhau: `chunk → embed → search → build_prompt → call_llm`.
```python
def greet(name: str, polite: bool = True) -> str:
    """Docstring: mô tả hàm làm gì."""
    if polite:
        return f"Xin chào {name}"
    return f"Ê {name}"

greet("Phúc")                  # 'Xin chào Phúc'
greet("Phúc", polite=False)    # 'Ê Phúc'
```
- `name: str`, `-> str` là **type hint**: ghi chú kiểu, Python không bắt buộc nhưng giúp đọc code và editor gợi ý.
- `polite: bool = True` là **tham số mặc định**: không truyền thì dùng `True`.
- Không có `return` → hàm trả về `None`.

**lambda** = hàm 1 dòng không tên, hay dùng làm `key=`:
```python
pairs = [("a", 0.2), ("b", 0.9)]
sorted(pairs, key=lambda p: p[1])   # sắp theo phần tử thứ 2
```

**Nối chuỗi nhiều dòng** (để build prompt):
```python
lines = ["Dòng 1", "Dòng 2"]
"\n".join(lines)     # 'Dòng 1\nDòng 2'   (\n = xuống dòng)
```

➡️ **Làm bài:** `build_prompt`. Gợi ý: tạo list `lines` bắt đầu bằng `"Context:"`, dùng `enumerate(contexts[:max_ctx], start=1)` để thêm `f"[{i}] {ctx}"`, thêm dòng Question, rồi `"\n".join(lines)`.

---

## Block 4 — File & JSON (30')

JSON là "ngôn ngữ chung" của API và LLM. Trong Python, JSON ↔ dict/list.
```python
import json
from pathlib import Path

data = {"name": "Phúc", "tags": ["ai", "rag"]}

text = json.dumps(data, ensure_ascii=False)   # dict → chuỗi JSON
back = json.loads(text)                        # chuỗi JSON → dict

# Ghi file — `with` tự đóng file khi xong, kể cả khi lỗi
with open("data.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False)

# Đọc file
with open("data.json", encoding="utf-8") as f:
    loaded = json.load(f)

# pathlib — làm việc với đường dẫn gọn hơn
p = Path("docs")
for file in p.glob("*.txt"):                  # mọi file .txt trong thư mục docs
    print(file.name, len(file.read_text(encoding="utf-8")))
```
⚠️ Luôn ghi `encoding="utf-8"` — Windows mặc định không phải utf-8, tiếng Việt sẽ lỗi.

➡️ **Làm bài:** `save_and_load`.

---

## Block 5 — Xử lý lỗi (30')

Gọi LLM thường gặp lỗi: mạng rớt, rate limit, LLM trả JSON hỏng. Không xử lý → chương trình chết.
```python
try:
    x = int("abc")              # lỗi: không đổi được thành số
except ValueError as e:
    print("Lỗi:", e)
    x = 0
print(x)                        # 0 — chương trình vẫn chạy tiếp

def check_k(k):
    if k <= 0:
        raise ValueError("k phải > 0")   # tự báo lỗi khi đầu vào sai
```
- `json.loads` gặp chuỗi hỏng sẽ báo `json.JSONDecodeError`.
- Chỉ bắt đúng loại lỗi bạn dự đoán, đừng `except:` trống (sẽ nuốt mất cả bug thật).

Xóa "vỏ" chuỗi:
```python
s = "```json\n{}\n```"
s.strip()                        # bỏ khoảng trắng/xuống dòng 2 đầu
s.removeprefix("```json")        # bỏ đầu nếu có
s.removesuffix("```")            # bỏ đuôi nếu có
```

➡️ **Làm bài:** `parse_llm_json`.

---

## Block 6 — Class & dataclass (45')

Class = khuôn để tạo object gom **dữ liệu + hành vi**. Ví dụ 1 chunk có text, nguồn, điểm.
```python
class Dog:
    def __init__(self, name):     # hàm tạo, chạy khi Dog(...)
        self.name = name          # self = chính object đó
    def bark(self):               # method — hàm thuộc object
        return f"{self.name}: gâu"

d = Dog("Lu")
d.name       # 'Lu'
d.bark()     # 'Lu: gâu'
```
`@dataclass` viết hộ `__init__` khi class chủ yếu chứa dữ liệu:
```python
from dataclasses import dataclass

@dataclass
class Doc:
    title: str
    score: float = 0.0          # có giá trị mặc định

doc = Doc("RAG intro")
print(doc)            # Doc(title='RAG intro', score=0.0)  — in đẹp sẵn
doc.score = 0.8
```
Sau này **Pydantic** (dùng rất nhiều với LLM structured output) trông y hệt dataclass.

➡️ **Làm bài:** `Chunk.cite`.

---

## Block 7 — Generator `yield` (30')

`return` trả 1 lần rồi kết thúc. `yield` trả **từng phần một**, tạm dừng, lần sau chạy tiếp. Đây chính là cách ChatGPT hiện chữ dần dần (streaming).
```python
def count_up(n):
    for i in range(n):
        yield i            # trả i, tạm dừng tại đây

for x in count_up(3):
    print(x)               # 0, 1, 2

gen = count_up(3)
list(gen)                  # [0, 1, 2] — lấy hết một lượt
"".join(["a", "b"])        # 'ab'
```
Lợi ích: không phải chờ có toàn bộ kết quả, và không tốn RAM cho dữ liệu lớn.

➡️ **Làm bài:** `fake_stream`.

---

## Block 8 — Async: chạy song song khi chờ mạng (30')

Gọi LLM mất ~1–5 giây, phần lớn là **chờ mạng**. Gọi 10 lần nối tiếp = 10× chờ. Async cho phép **chờ cùng lúc**.
```python
import asyncio, time

async def fetch(name):              # async def = hàm "có thể chờ"
    await asyncio.sleep(1)          # await = chờ, trong lúc đó việc khác được chạy
    return f"xong {name}"

async def main():
    # Nối tiếp: ~2 giây
    a = await fetch("A")
    b = await fetch("B")
    # Song song: ~1 giây
    results = await asyncio.gather(fetch("C"), fetch("D"))
    print(results)                  # ['xong C', 'xong D'] — đúng thứ tự

t = time.perf_counter()
asyncio.run(main())                 # điểm khởi động thế giới async
print(f"{time.perf_counter() - t:.1f}s")
```
Với list: `asyncio.gather(*[fetch(x) for x in items])` — dấu `*` "rải" list thành từng tham số.

➡️ **Làm bài:** `ask_all`.

---

## Block 9 — Gọi HTTP API (30')

Mọi LLM API (Claude, OpenAI...) bản chất là: gửi HTTP request chứa JSON → nhận JSON về.
```python
import httpx      # pip install httpx (trong venv)

resp = httpx.get("https://api.github.com/repos/python/cpython")
print(resp.status_code)          # 200 = OK, 4xx = lỗi phía bạn, 5xx = lỗi server
data = resp.json()               # JSON → dict
print(data["stargazers_count"])

# POST gửi JSON (đây là hình dạng gọi LLM ở Day 8)
resp = httpx.post("https://httpbin.org/post", json={"question": "RAG là gì?"}, timeout=30)
print(resp.json()["json"])
```

➡️ **Làm bài:** `http_demo`, rồi gọi thử: thêm `http_demo()` vào cuối file.

---

## Khi bị kẹt
- Đọc **dòng cuối** của lỗi trước (vd `KeyError: 'x'`), rồi tìm số dòng `line N` trong file của bạn.
- Lỗi hay gặp: `IndentationError` (thụt lề sai), `NameError` (gõ sai tên biến), `KeyError` (dict không có key → dùng `.get`), `TypeError` (sai kiểu, vd cộng str với int).
- In ra để xem: `print(type(x), x)`.
- Hỏi Claude: dán code + lỗi, hỏi "vì sao lỗi" — **đừng** xin lời giải cả bài.

## Xong Day 0 khi
- [ ] `python lab.py` in `Day 0 OK`
- [ ] `http_demo()` chạy được
- [ ] Ghi 3 lỗi bạn gặp + cách sửa vào `NOTES.md`
- [ ] Bonus: viết lại `RAG/day01/lab.py` dùng `@dataclass Chunk` và đọc docs từ thư mục bằng `pathlib`
