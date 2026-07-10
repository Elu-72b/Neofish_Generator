import io
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FONT_PATH = Path(__file__).parent / "static" / "fonts" / "ShipporiMincho-ExtraBold.ttf"


def add_name_to_image(image_bytes: bytes, name: str) -> bytes:
    """生成画像の右下に和名を白文字+黒フチで焼き込んでPNGバイト列を返す"""
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    draw = ImageDraw.Draw(img)

    # 画像幅に応じてフォントサイズを決める(幅の約5%)
    font_size = max(20, img.width // 20)
    font = ImageFont.truetype(str(FONT_PATH), font_size)

    margin = font_size // 2
    # テキストの描画サイズを測って右下座標を計算
    bbox = draw.textbbox((0, 0), name, font=font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]
    x = img.width - text_w - margin
    y = img.height - text_h - margin * 2

    # どんな背景色でも読めるように黒フチ付きで描く
    draw.text((x, y), name, font=font, fill="white",
              stroke_width=max(2, font_size // 12), stroke_fill="black")

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()
