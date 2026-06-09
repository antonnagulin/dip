from decimal import Decimal

from sqlalchemy import asc
from sqlalchemy import desc
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.models.order import OrderItem
from app.models.product import Category
from app.models.product import Manufacturer
from app.models.product import Product
from app.models.product import Supplier
from app.models.product import Unit


def get_filtered_products(
    db: Session,
    search_text: str = "",
    supplier_id: int | None = None,
    sort_order: str = "none"
) -> list[Product]:
    query = db.query(Product).join(
        Category,
        isouter=True
    ).join(
        Manufacturer,
        isouter=True
    ).join(
        Supplier,
        isouter=True
    ).join(
        Unit,
        isouter=True
    )
    if supplier_id:
        query = query.filter(Product.supplier_id == supplier_id)
    if search_text.strip():
        search_pattern = f"%{search_text.strip()}%"
        query = query.filter(or_(
            Product.product_name.ilike(search_pattern),
            Product.description.ilike(search_pattern),
            Category.category_name.ilike(search_pattern),
            Manufacturer.manufacturer_name.ilike(search_pattern),
            Supplier.supplier_name.ilike(search_pattern),
            Unit.unit_name.ilike(search_pattern)
        ))
    if sort_order == "asc":
        query = query.order_by(asc(Product.stock_quantity))
    elif sort_order == "desc":
        query = query.order_by(desc(Product.stock_quantity))
    else:
        query = query.order_by(Product.product_id)
    return query.all()


def product_in_orders(db: Session, product_id: int) -> bool:
    order_item = db.query(OrderItem).filter(
        OrderItem.product_id == product_id
    ).first()
    return order_item is not None


def calculate_discounted_price(price: Decimal, discount: int) -> Decimal:
    return price * Decimal(100 - discount) / Decimal(100)
