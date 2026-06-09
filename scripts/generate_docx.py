from pathlib import Path

from docx import Document
from docx.shared import Inches

ROOT_DIR = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT_DIR / "docs"
IMG_DIR = ROOT_DIR / "app" / "static" / "img"


def build_report() -> None:
    document = Document()
    document.add_heading("Отчёт о тестировании модуля 2 — ВелоМаркет", level=1)
    document.add_paragraph(
        "Документ содержит скриншоты корректной работы системы "
        "продажи велосипедов (вариант В2_КОД 09.02.07-2-2026-БУ)."
    )
    sections = [
        ("Окно входа в систему", IMG_DIR / "screenshot_login.png"),
        ("Список товаров (гость)", IMG_DIR / "screenshot_products_guest.png"),
        ("Список товаров (администратор)", IMG_DIR / "screenshot_products_admin.png"),
        ("Форма добавления товара", IMG_DIR / "screenshot_product_form.png"),
        ("Список заказов", IMG_DIR / "screenshot_orders.png"),
    ]
    for title, image_path in sections:
        document.add_heading(title, level=2)
        if image_path.exists():
            document.add_picture(str(image_path), width=Inches(6))
        else:
            document.add_paragraph(
                f"Скриншот не найден: {image_path.name}. "
                "Сделайте снимок экрана после запуска приложения и сохраните файл."
            )
    output_path = DOCS_DIR / "module2_testing_report.docx"
    document.save(output_path)
    print(f"Report saved to {output_path}")


if __name__ == "__main__":
    build_report()
