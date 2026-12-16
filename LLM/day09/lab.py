"""Day 9 — Multimodal (vision) + mini project: receipt scanner web app.
Ảnh mẫu:   python LLM/day09/make_samples.py
Self-test: python LLM/day09/lab.py --test      Server: python LLM/day09/lab.py -> http://localhost:8000
"""

import asyncio
import base64
import io
import mimetypes
import sys
from pathlib import Path
from typing import Literal

import openai
from fastapi import FastAPI, HTTPException, UploadFile
from fastapi.responses import FileResponse
from PIL import Image, UnidentifiedImageError
from pydantic import BaseModel, Field

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # để import LLM/llm.py
from llm import VISION_MODEL, client  # noqa: E402

HERE = Path(__file__).parent
SAMPLES = HERE / "samples"
ALLOWED = {"PNG": "image/png", "JPEG": "image/jpeg", "WEBP": "image/webp"}  # Pillow format -> MIME
MAX_BYTES = 5 * 1024 * 1024  # 5MB


# 1. Ảnh -> data URL base64: "data:image/png;base64,iVBOR..."
def to_data_url(data: bytes, mime: str) -> str:
    return f"data:{mime};base64,{base64.b64encode(data).decode()}"


def file_to_data_url(path: Path) -> str:
    mime = mimetypes.guess_type(path)[0] or "image/png"
    return to_data_url(path.read_bytes(), mime)


# 2. Hỏi về 1 ảnh: content là LIST gồm phần text + phần image_url
def describe(data_url: str, question: str) -> str:
    resp = client.chat.completions.create(
        model=VISION_MODEL,
        temperature=0,
        messages=[{
            "role": "user",
            "content": [
                {"type": "text", "text": question},
                {"type": "image_url", "image_url": {"url": data_url}},
            ],
        }],
    )
    return resp.choices[0].message.content or ""


# 3. Đọc hoá đơn từ ảnh -> Receipt (vision + structured output Day 7)
class LineItem(BaseModel):
    name: str
    quantity: int = Field(ge=1)
    unit_price_vnd: int = Field(ge=0)


class Receipt(BaseModel):
    store: str
    category: Literal["food", "electronics", "other"]
    items: list[LineItem]
    total_vnd: int


def read_receipt(data_url: str) -> Receipt:
    resp = client.chat.completions.create(
        model=VISION_MODEL,
        temperature=0,
        messages=[{
            "role": "user",
            "content": [
                {"type": "text", "text": "Extract this Vietnamese receipt. Prices are VND integers (32.000đ -> 32000)."},
                {"type": "image_url", "image_url": {"url": data_url}},
            ],
        }],
        response_format={"type": "json_schema",
                         "json_schema": {"name": "Receipt", "schema": Receipt.model_json_schema(), "strict": True}},
    )
    return Receipt.model_validate_json(resp.choices[0].message.content)


def total_ok(r: Receipt) -> bool:
    return sum(i.quantity * i.unit_price_vnd for i in r.items) == r.total_vnd


# 4. Web API: upload ảnh -> JSON hoá đơn
app = FastAPI(title="Day 9 Receipt Scanner")


class ScanOut(BaseModel):
    receipt: Receipt
    total_ok: bool


def sniff_image(data: bytes) -> str | None:
    """MIME thật đọc từ nội dung file (không tin content_type client gửi). Không phải ảnh hợp lệ -> None."""
    try:
        with Image.open(io.BytesIO(data)) as img:
            fmt = img.format
            img.verify()  # kiểm tra file không hỏng / không giả mạo
    except (UnidentifiedImageError, OSError, SyntaxError):
        return None
    return ALLOWED.get(fmt)


@app.post("/receipt", response_model=ScanOut)
async def scan(file: UploadFile) -> ScanOut:
    data = await file.read(MAX_BYTES + 1)  # đọc tối đa MAX+1 byte, không nạp cả file khổng lồ vào RAM
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "Image too large (max 5MB)")
    mime = sniff_image(data)
    if mime is None:
        raise HTTPException(415, "Only PNG/JPEG/WEBP images")
    try:
        # read_receipt dùng client đồng bộ -> chạy ở thread riêng để không chặn event loop
        r = await asyncio.to_thread(read_receipt, to_data_url(data, mime))
    except openai.APIError:
        raise HTTPException(503, "AI service unavailable")
    return ScanOut(receipt=r, total_ok=total_ok(r))


@app.get("/")
def index() -> FileResponse:
    return FileResponse(HERE / "index.html")


def self_test() -> None:
    from fastapi.testclient import TestClient

    assert SAMPLES.exists(), "chạy trước: python LLM/day09/make_samples.py"

    # 1
    assert to_data_url(b"hi", "image/png") == "data:image/png;base64,aGk="

    # 2
    ans = describe(file_to_data_url(SAMPLES / "shapes.png"), "What shapes and colors are in this image? Answer briefly.")
    print("2.", ans)
    assert "red" in ans.lower() and "blue" in ans.lower()

    # 3
    r = read_receipt(file_to_data_url(SAMPLES / "receipt_food.png"))
    print("3.", r)
    assert r.total_vnd == 97_000 and len(r.items) == 3 and r.category == "food"

    # 4
    tc = TestClient(app)
    with open(SAMPLES / "receipt_tech.png", "rb") as f:
        res = tc.post("/receipt", files={"file": ("receipt_tech.png", f, "image/png")})
    print("4.", res.status_code, res.json())
    assert res.status_code == 200 and res.json()["receipt"]["total_vnd"] == 1_190_000
    assert tc.post("/receipt", files={"file": ("a.txt", b"hello", "text/plain")}).status_code == 415
    assert tc.post("/receipt", files={"file": ("big.png", b"0" * (MAX_BYTES + 1), "image/png")}).status_code == 413
    # giả mạo: file text nhưng khai content_type image/png -> vẫn phải bị chặn
    assert tc.post("/receipt", files={"file": ("fake.png", b"not really a png", "image/png")}).status_code == 415
    # loại ảnh lấy từ nội dung file, không từ tên file hay header
    assert sniff_image((SAMPLES / "shapes.png").read_bytes()) == "image/png"

    print("Day 9 done!")


if __name__ == "__main__":
    if "--test" in sys.argv:
        self_test()
    else:
        import uvicorn

        uvicorn.run(app, host="127.0.0.1", port=8000)
