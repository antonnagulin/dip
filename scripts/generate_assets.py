from pathlib import Path

from PIL import Image
from PIL import ImageDraw
from PIL import ImageFont

ROOT_DIR = Path(__file__).resolve().parent.parent
IMG_DIR = ROOT_DIR / "app" / "static" / "img"
IMG_DIR.mkdir(parents=True, exist_ok=True)


def create_picture_placeholder() -> None:
    image = Image.new("RGB", (300, 200), (230, 230, 230))
    draw = ImageDraw.Draw(image)
    draw.rectangle((20, 20, 280, 180), outline=(150, 150, 150), width=2)
    draw.text((88, 92), "Нет фото", fill=(100, 100, 100))
    image.save(IMG_DIR / "picture.png")


def create_logo() -> None:
    image = Image.new("RGB", (128, 128), (37, 99, 235))
    draw = ImageDraw.Draw(image)
    draw.ellipse((24, 24, 104, 104), outline=(255, 255, 255), width=6)
    draw.line((64, 34, 64, 94), fill=(255, 255, 255), width=5)
    draw.line((34, 64, 94, 64), fill=(255, 255, 255), width=5)
    image.save(IMG_DIR / "logo.png")
    favicon = image.resize((32, 32), Image.Resampling.LANCZOS)
    favicon.save(IMG_DIR / "favicon.ico")


if __name__ == "__main__":
    create_picture_placeholder()
    create_logo()
    print(f"Assets generated in {IMG_DIR}")
