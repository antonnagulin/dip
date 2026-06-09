from sqlalchemy import Column
from sqlalchemy import DateTime
from sqlalchemy import ForeignKey
from sqlalchemy import Integer
from sqlalchemy import Numeric
from sqlalchemy import String
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


class OrderStatus(Base):

    __tablename__ = "order_statuses"

    status_id = Column(
        Integer,
        primary_key=True
    )

    status_name = Column(
        String(100),
        unique=True,
        nullable=False
    )


class Order(Base):

    __tablename__ = "orders"

    order_id = Column(
        Integer,
        primary_key=True
    )

    order_article = Column(
        String(50),
        unique=True,
        nullable=False
    )

    status_id = Column(
        Integer,
        ForeignKey("order_statuses.status_id"),
        nullable=False
    )

    pickup_address = Column(
        String(255),
        nullable=False
    )

    customer_id = Column(
        Integer,
        ForeignKey("users.user_id"),
        nullable=False
    )

    manager_id = Column(
        Integer,
        ForeignKey("users.user_id"),
        nullable=True
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    delivery_date = Column(
        DateTime(timezone=True),
        nullable=True
    )

    status = relationship("OrderStatus")
    customer = relationship(
        "User",
        foreign_keys=[customer_id]
    )
    manager = relationship(
        "User",
        foreign_keys=[manager_id]
    )
    items = relationship(
        "OrderItem",
        cascade="all, delete-orphan",
        back_populates="order"
    )


class OrderItem(Base):

    __tablename__ = "order_items"

    order_item_id = Column(
        Integer,
        primary_key=True
    )

    order_id = Column(
        Integer,
        ForeignKey("orders.order_id"),
        nullable=False
    )

    product_id = Column(
        Integer,
        ForeignKey("products.product_id"),
        nullable=False
    )

    quantity = Column(
        Integer,
        nullable=False
    )

    unit_price = Column(
        Numeric(10, 2),
        nullable=False
    )

    order = relationship(
        "Order",
        back_populates="items"
    )
    product = relationship("Product")
