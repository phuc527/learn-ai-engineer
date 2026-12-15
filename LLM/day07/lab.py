"""Day 7 — Structured outputs, error handling, guardrails. Fix every TODO, then run: python LLM/day07/lab.py"""

import re
import sys
from pathlib import Path
from typing import Literal, TypeVar

import openai
from pydantic import BaseModel, Field

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # để import LLM/llm.py
from llm import MODEL, client  # noqa: E402

T = TypeVar("T", bound=BaseModel)


# 1. Structured output tổng quát: trả về instance của `schema` bất kỳ
def structured(prompt: str, schema: type[T], system: str = "Extract the information.") -> T:
    resp = client.chat.completions.create(
        model=MODEL,
        temperature=0,
        messages=[{"role": "system", "content": system}, {"role": "user", "content": prompt}],
        response_format={"type": "json_schema",
                         "json_schema": {"name": schema.__name__,
                                         "schema": schema.model_json_schema(),
                                         "strict": True}},
    )
    return schema.model_validate_json(resp.choices[0].message.content)


# 2. Schema lồng nhau: hoá đơn có nhiều món, category giới hạn bằng Literal
class LineItem(BaseModel):
    name: str
    quantity: int = Field(ge=1)
    unit_price_vnd: int = Field(ge=0)


class Receipt(BaseModel):
    store: str
    category: Literal["food", "electronics", "other"]
    items: list[LineItem]
    total_vnd: int


def receipt_total_ok(r: Receipt) -> bool:
    return sum(i.quantity * i.unit_price_vnd for i in r.items) == r.total_vnd


# 3. Xử lý lỗi SDK: trả (text, None) nếu ok, (None, "thông báo lỗi") nếu lỗi
def safe_chat(c: openai.OpenAI, prompt: str) -> tuple[str | None, str | None]:
    try:
        resp = c.chat.completions.create(model=MODEL, messages=[{"role": "user", "content": prompt}], timeout=10)
        return (resp.choices[0].message.content, None)
    except openai.APIConnectionError:
        return (None, "Cannot reach the AI service.")
    except openai.RateLimitError:
        return (None, "Too many requests, try again later.")
    except openai.APIStatusError as e:
        return (None, f"AI service error {e.status_code}.")


# 4. Input guardrail: che email + số điện thoại VN, chặn input quá dài
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
PHONE = re.compile(r"(?:\+84|0)\d{9}\b")


def sanitize_input(text: str, max_chars: int = 2000) -> str:
    if len(text) > max_chars:
        raise ValueError("Input too long")
    return PHONE.sub("[PHONE]", EMAIL.sub("[EMAIL]", text))


# 5. Output guardrail: phân loại ticket hỗ trợ, model trả lung tung -> fallback "other"
class Ticket(BaseModel):
    category: Literal["billing", "bug", "feature_request", "other"]
    urgent: bool


def triage(message: str) -> Ticket:
    try:
        clean = sanitize_input(message)
        return structured(clean, Ticket, system="Classify this customer support message.")
    except Exception:
        return Ticket(category="other", urgent=False)


if __name__ == "__main__":
    print("Model:", MODEL)

    # 1
    class City(BaseModel):
        city: str
        country: str

    c = structured("Ha Long Bay is a famous place in northern Vietnam, near Ha Long city.", City)
    print("1.", c)
    assert isinstance(c, City) and "vietnam" in c.country.lower()

    # 2
    text = ("Bách Hoá Xanh - Hoá đơn: 2 hộp sữa tươi x 32.000đ, 1 ổ bánh mì x 15.000đ, "
            "3 chai nước suối x 6.000đ. Tổng cộng: 97.000đ")
    r = structured(text, Receipt, system="Extract the receipt. Prices are in VND as integers.")
    print("2.", r)
    assert r.category == "food" and len(r.items) == 3 and r.total_vnd == 97_000
    assert receipt_total_ok(r), "tổng các món phải khớp total — model đọc sai số?"
    assert not receipt_total_ok(r.model_copy(update={"total_vnd": 1}))

    # 3: client trỏ tới cổng không tồn tại -> lỗi kết nối, không crash
    bad = openai.OpenAI(base_url="http://localhost:1/v1", api_key="x", max_retries=0)
    text, err = safe_chat(bad, "hi")
    print("3.", err)
    assert text is None and err == "Cannot reach the AI service."
    text, err = safe_chat(client, "Say OK")
    assert text and err is None

    # 4
    s = sanitize_input("Liên hệ tôi: lan.nguyen@gmail.com hoặc 0912345678 nhé")
    print("4.", s)
    assert s == "Liên hệ tôi: [EMAIL] hoặc [PHONE] nhé"
    try:
        sanitize_input("x" * 3000)
        raise AssertionError("phải chặn input quá dài")
    except ValueError:
        pass

    # 5
    t = triage("I was charged twice for my subscription this month! Please refund ASAP. My email is a@b.com")
    print("5.", t)
    assert t.category == "billing" and t.urgent is True
    t2 = triage("x" * 3000)  # sanitize raise -> fallback
    assert t2 == Ticket(category="other", urgent=False)

    print("Day 7 done!")
