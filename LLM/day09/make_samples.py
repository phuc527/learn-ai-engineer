"""Tạo ảnh mẫu cho Day 9 (dữ liệu giả). Chạy: python LLM/day09/make_samples.py"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = Path(__file__).parent / "samples"
FONT = "C:/Windows/Fonts/arial.ttf"  # Arial có đủ dấu tiếng Việt


def font(size: int) -> ImageFont.FreeTypeFont:
    try:
        return ImageFont.truetype(FONT, size)
    except OSError:
        return ImageFont.load_default(size)


def receipt(path: Path, store: str, items: list[tuple[str, int, int]]) -> int:
    """Vẽ hoá đơn, trả về tổng tiền (để test biết đáp án đúng)."""
    img = Image.new("RGB", (520, 160 + 44 * len(items) + 120), "white")
    d = ImageDraw.Draw(img)
    d.text((260, 40), store, fill="black", font=font(30), anchor="mm")
    d.text((260, 80), "HOÁ ĐƠN BÁN HÀNG", fill="black", font=font(20), anchor="mm")
    y = 130
    d.text((30, y), "Tên hàng", fill="black", font=font(18))
    d.text((300, y), "SL", fill="black", font=font(18))
    d.text((490, y), "Đơn giá", fill="black", font=font(18), anchor="ra")
    d.line((30, y + 30, 490, y + 30), fill="black", width=1)
    total = 0
    for name, qty, price in items:
        y += 44
        d.text((30, y), name, fill="black", font=font(18))
        d.text((300, y), str(qty), fill="black", font=font(18))
        d.text((490, y), f"{price:,}đ".replace(",", "."), fill="black", font=font(18), anchor="ra")
        total += qty * price
    y += 50
    d.line((30, y, 490, y), fill="black", width=2)
    d.text((30, y + 15), "TỔNG CỘNG", fill="black", font=font(22))
    d.text((490, y + 15), f"{total:,}đ".replace(",", "."), fill="black", font=font(22), anchor="ra")
    img.save(path)
    return total


def shapes(path: Path) -> None:
    img = Image.new("RGB", (480, 320), "white")
    d = ImageDraw.Draw(img)
    d.ellipse((40, 80, 200, 240), fill="red")
    d.rectangle((280, 80, 440, 240), fill="blue")
    img.save(path)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    t1 = receipt(OUT / "receipt_food.png", "BÁCH HOÁ XANH",
                 [("Sữa tươi", 2, 32000), ("Bánh mì", 1, 15000), ("Nước suối", 3, 6000)])
    t2 = receipt(OUT / "receipt_tech.png", "THẾ GIỚI DI ĐỘNG",
                 [("Tai nghe Bluetooth", 1, 890000), ("Cáp sạc USB-C", 2, 150000)])
    shapes(OUT / "shapes.png")
    # Ảnh mờ dần (giả lập chụp rung tay) để thử độ bền của model
    src = Image.open(OUT / "receipt_food.png")
    for radius in (1, 2, 3):
        src.filter(ImageFilter.GaussianBlur(radius)).save(OUT / f"receipt_food_blur{radius}.png")
    print("Saved to", OUT, "| totals:", t1, t2)
