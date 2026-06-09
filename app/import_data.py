import csv
from decimal import Decimal
from pathlib import Path

from sqlalchemy.orm import Session

from app.models.order import Order
from app.models.order import OrderItem
from app.models.order import OrderStatus
from app.models.product import Category
from app.models.product import Manufacturer
from app.models.product import Product
from app.models.product import Supplier
from app.models.product import Unit
from app.models.user import Role
from app.models.user import User

IMPORT_DIR = Path(__file__).resolve().parent / "resources" / "import"


def hash_password(plain_text: str) -> str:
    from hashlib import sha256

    return sha256(plain_text.encode("utf-8")).hexdigest()


def read_csv_file(file_name: str) -> list[dict[str, str]]:
    file_path = IMPORT_DIR / file_name
    with file_path.open("r", encoding="utf-8-sig", newline="") as csv_file:
        reader = csv.DictReader(csv_file, delimiter=";")
        return [row for row in reader]


def get_or_create_role(db: Session, role_name: str) -> Role:
    role = db.query(Role).filter(Role.role_name == role_name).first()
    if role is None:
        role = Role(role_name=role_name)
        db.add(role)
        db.flush()
    return role


def get_or_create_category(db: Session, category_name: str) -> Category:
    category = db.query(Category).filter(
        Category.category_name == category_name
    ).first()
    if category is None:
        category = Category(category_name=category_name)
        db.add(category)
        db.flush()
    return category


def get_or_create_manufacturer(db: Session, manufacturer_name: str) -> Manufacturer:
    manufacturer = db.query(Manufacturer).filter(
        Manufacturer.manufacturer_name == manufacturer_name
    ).first()
    if manufacturer is None:
        manufacturer = Manufacturer(manufacturer_name=manufacturer_name)
        db.add(manufacturer)
        db.flush()
    return manufacturer


def get_or_create_supplier(db: Session, supplier_name: str) -> Supplier:
    supplier = db.query(Supplier).filter(
        Supplier.supplier_name == supplier_name
    ).first()
    if supplier is None:
        supplier = Supplier(supplier_name=supplier_name)
        db.add(supplier)
        db.flush()
    return supplier


def get_or_create_unit(db: Session, unit_name: str) -> Unit:
    unit = db.query(Unit).filter(Unit.unit_name == unit_name).first()
    if unit is None:
        unit = Unit(unit_name=unit_name)
        db.add(unit)
        db.flush()
    return unit


def import_roles(db: Session) -> None:
    for role_name in ("guest", "client", "manager", "admin"):
        get_or_create_role(db, role_name)


def import_users(db: Session) -> None:
    for row in read_csv_file("user_import.csv"):
        role = get_or_create_role(db, row["role_name"])
        existing_user = db.query(User).filter(User.login == row["login"]).first()
        if existing_user is not None:
            continue
        db.add(User(
            login=row["login"],
            password_hash=hash_password(row["password"]),
            full_name=row["full_name"],
            role_id=role.role_id
        ))
    db.flush()


def import_products(db: Session) -> None:
    for row in read_csv_file("product_import.csv"):
        existing_product = db.query(Product).filter(
            Product.product_name == row["product_name"]
        ).first()
        if existing_product is not None:
            continue
        image_file = row.get("image_file", "").strip()
        image_path = ""
        if image_file:
            image_path = f"/static/uploads/{image_file}"
        db.add(Product(
            category_id=get_or_create_category(db, row["category_name"]).category_id,
            manufacturer_id=get_or_create_manufacturer(
                db,
                row["manufacturer_name"]
            ).manufacturer_id,
            supplier_id=get_or_create_supplier(db, row["supplier_name"]).supplier_id,
            unit_id=get_or_create_unit(db, row["unit_name"]).unit_id,
            product_name=row["product_name"],
            description=row["description"],
            price=Decimal(row["price"]),
            discount=int(row["discount"]),
            image_path=image_path or None,
            stock_quantity=int(row["stock_quantity"])
        ))
    db.flush()


def import_order_statuses(db: Session) -> None:
    for row in read_csv_file("order_status_import.csv"):
        existing_status = db.query(OrderStatus).filter(
            OrderStatus.status_name == row["status_name"]
        ).first()
        if existing_status is None:
            db.add(OrderStatus(status_name=row["status_name"]))
    db.flush()


def import_orders(db: Session) -> None:
    for row in read_csv_file("order_import.csv"):
        existing_order = db.query(Order).filter(
            Order.order_article == row["order_article"]
        ).first()
        if existing_order is not None:
            continue
        status = db.query(OrderStatus).filter(
            OrderStatus.status_name == row["status_name"]
        ).first()
        customer = db.query(User).filter(
            User.login == row["customer_login"]
        ).first()
        manager = db.query(User).filter(
            User.login == row["manager_login"]
        ).first()
        delivery_date = None
        delivery_value = row.get("delivery_date", "").strip()
        if delivery_value:
            from datetime import datetime

            delivery_date = datetime.strptime(delivery_value, "%Y-%m-%d")
        db.add(Order(
            order_article=row["order_article"],
            status_id=status.status_id,
            pickup_address=row["pickup_address"],
            customer_id=customer.user_id,
            manager_id=manager.user_id if manager else None,
            delivery_date=delivery_date
        ))
    db.flush()


def import_order_items(db: Session) -> None:
    for row in read_csv_file("order_item_import.csv"):
        order = db.query(Order).filter(
            Order.order_article == row["order_article"]
        ).first()
        product = db.query(Product).filter(
            Product.product_name == row["product_name"]
        ).first()
        if order is None or product is None:
            continue
        existing_item = db.query(OrderItem).filter(
            OrderItem.order_id == order.order_id,
            OrderItem.product_id == product.product_id
        ).first()
        if existing_item is not None:
            continue
        db.add(OrderItem(
            order_id=order.order_id,
            product_id=product.product_id,
            quantity=int(row["quantity"]),
            unit_price=Decimal(row["unit_price"])
        ))
    db.flush()


def load_import_data(db: Session) -> None:
    if db.query(Role).count() > 0:
        return
    import_roles(db)
    import_users(db)
    import_products(db)
    import_order_statuses(db)
    import_orders(db)
    import_order_items(db)
    db.commit()
