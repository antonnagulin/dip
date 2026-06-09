from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy import ForeignKey
from sqlalchemy import Numeric
from sqlalchemy import Text
from sqlalchemy.orm import relationship

from app.database import Base


class Category(Base):

    __tablename__ = "categories"

    category_id = Column(
        Integer,
        primary_key=True
    )

    category_name = Column(
        String,
        unique=True,
        nullable=False
    )


class Manufacturer(Base):

    __tablename__ = "manufacturers"

    manufacturer_id = Column(
        Integer,
        primary_key=True
    )

    manufacturer_name = Column(
        String,
        unique=True,
        nullable=False
    )


class Supplier(Base):

    __tablename__ = "suppliers"

    supplier_id = Column(
        Integer,
        primary_key=True
    )

    supplier_name = Column(
        String,
        unique=True,
        nullable=False
    )


class Unit(Base):

    __tablename__ = "units"

    unit_id = Column(
        Integer,
        primary_key=True
    )

    unit_name = Column(
        String,
        unique=True,
        nullable=False
    )


class Product(Base):

    __tablename__ = "products"

    product_id = Column(
        Integer,
        primary_key=True
    )

    category_id = Column(
        Integer,
        ForeignKey("categories.category_id"),
        nullable=False
    )

    manufacturer_id = Column(
        Integer,
        ForeignKey("manufacturers.manufacturer_id"),
        nullable=False
    )

    supplier_id = Column(
        Integer,
        ForeignKey("suppliers.supplier_id"),
        nullable=False
    )

    unit_id = Column(
        Integer,
        ForeignKey("units.unit_id"),
        nullable=False
    )

    product_name = Column(
        String,
        nullable=False
    )

    description = Column(Text)

    price = Column(
        Numeric(10, 2)
    )

    discount = Column(
        Integer,
        default=0
    )

    image_path = Column(String)

    stock_quantity = Column(
        Integer,
        default=0,
        nullable=False
    )

    category = relationship("Category")
    manufacturer = relationship("Manufacturer")
    supplier = relationship("Supplier")
    unit = relationship("Unit")