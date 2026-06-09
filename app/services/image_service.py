import uuid
from pathlib import Path

from fastapi import UploadFile
from PIL import Image

UPLOAD_DIR = Path("app/static/uploads")
TARGET_SIZE = (300, 200)


def ensure_upload_dir() -> None:
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


def save_product_image(upload_file: UploadFile) -> str:
    ensure_upload_dir()
    file_extension = Path(upload_file.filename or "image.png").suffix.lower()
    if file_extension not in {".png", ".jpg", ".jpeg", ".webp"}:
        raise ValueError(
            "Недопустимый формат изображения. Используйте PNG, JPG или WEBP."
        )
    file_name = f"{uuid.uuid4().hex}{file_extension}"
    file_path = UPLOAD_DIR / file_name
    image = Image.open(upload_file.file)
    image = image.convert("RGB")
    image.thumbnail(TARGET_SIZE, Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", TARGET_SIZE, (245, 245, 245))
    offset_x = (TARGET_SIZE[0] - image.width) // 2
    offset_y = (TARGET_SIZE[1] - image.height) // 2
    canvas.paste(image, (offset_x, offset_y))
    canvas.save(file_path, quality=90)
    return f"/static/uploads/{file_name}"


def delete_product_image(image_path: str | None) -> None:
    if not image_path:
        return
    if not image_path.startswith("/static/uploads/"):
        return
    file_name = image_path.replace("/static/uploads/", "")
    file_path = UPLOAD_DIR / file_name
    if file_path.exists():
        file_path.unlink()
