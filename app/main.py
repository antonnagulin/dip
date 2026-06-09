from decimal import Decimal
from hashlib import sha256

from fastapi import Depends
from fastapi import FastAPI
from fastapi import Form
from fastapi import HTTPException
from fastapi import Request
from fastapi.responses import RedirectResponse
from fastapi.responses import Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from starlette.middleware.sessions import SessionMiddleware

from app.database import Base
from app.database import engine
from app.database import get_db
from app.models.order import Order
from app.models.order import OrderItem
from app.models.product import Category
from app.models.product import Manufacturer
from app.models.product import Product
from app.models.product import Supplier
from app.models.product import Unit
from app.models.user import Role
from app.models.user import User

app = FastAPI(title="Sport Store")
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")
app.add_middleware(SessionMiddleware, secret_key="SUPER_SECRET_KEY")

Base.metadata.create_all(bind=engine)


def hash_password(plain_text: str) -> str:
    return sha256(plain_text.encode("utf-8")).hexdigest()


def seed_data(db: Session) -> None:
    if db.query(Role).count() > 0:
        return

    role_guest = Role(role_name="guest")
    role_client = Role(role_name="client")
    role_manager = Role(role_name="manager")
    role_admin = Role(role_name="admin")
    db.add_all([role_guest, role_client, role_manager, role_admin])
    db.flush()

    users = [
        User(
            login="client",
            password_hash=hash_password("client123"),
            full_name="Иван Клиентов",
            role_id=role_client.role_id
        ),
        User(
            login="manager",
            password_hash=hash_password("manager123"),
            full_name="Мария Менеджер",
            role_id=role_manager.role_id
        ),
        User(
            login="admin",
            password_hash=hash_password("admin123"),
            full_name="Алексей Администратор",
            role_id=role_admin.role_id
        )
    ]
    db.add_all(users)

    category = Category(category_name="Кроссовки")
    manufacturer = Manufacturer(manufacturer_name="SportLine")
    supplier = Supplier(supplier_name="Active Trade")
    unit = Unit(unit_name="пара")
    db.add_all([category, manufacturer, supplier, unit])
    db.flush()

    products = [
        Product(
            category_id=category.category_id,
            manufacturer_id=manufacturer.manufacturer_id,
            supplier_id=supplier.supplier_id,
            unit_id=unit.unit_id,
            product_name="Кроссовки Sprint X",
            description="Легкие беговые кроссовки для ежедневных тренировок.",
            price=Decimal("5200.00"),
            discount=20,
            image_path="",
            stock_quantity=12
        ),
        Product(
            category_id=category.category_id,
            manufacturer_id=manufacturer.manufacturer_id,
            supplier_id=supplier.supplier_id,
            unit_id=unit.unit_id,
            product_name="Кроссовки Urban Fit",
            description="Универсальная модель для зала и повседневной носки.",
            price=Decimal("4500.00"),
            discount=10,
            image_path="",
            stock_quantity=0
        )
    ]
    db.add_all(products)
    db.flush()

    order = Order(customer_id=users[0].user_id, manager_id=users[1].user_id)
    db.add(order)
    db.flush()
    db.add(OrderItem(
        order_id=order.order_id,
        product_id=products[0].product_id,
        quantity=1,
        unit_price=products[0].price
    ))
    db.commit()


def get_current_user(request: Request, db: Session) -> User | None:
    user_id = request.session.get("user_id")
    if not user_id:
        return None
    return db.query(User).filter(User.user_id == user_id).first()


def role_name(user: User | None) -> str:
    if user is None:
        return "guest"
    return user.role.role_name


@app.on_event("startup")
def startup_seed() -> None:
    # Учебный режим: сбрасываем и пересоздаем схему,
    # чтобы структура таблиц всегда совпадала с текущими моделями.
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    db = next(get_db())
    try:
        seed_data(db)
    finally:
        db.close()


@app.get("/")
def login_page(request: Request):
    return templates.TemplateResponse(request, "login.html", {"error": ""})


@app.get("/api/docs")
def api_docs_redirect():
    return RedirectResponse("/docs", status_code=307)


@app.get("/favicon.ico")
def favicon():
    return Response(status_code=204)


@app.post("/login")
def login(
    request: Request,
    login: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.login == login).first()
    if not user or user.password_hash != hash_password(password):
        return templates.TemplateResponse(
            request,
            "login.html",
            {"error": "Неверный логин или пароль"},
            status_code=400
        )
    request.session["user_id"] = user.user_id
    return RedirectResponse("/products", status_code=303)


@app.get("/guest")
def guest_enter(request: Request):
    request.session.clear()
    return RedirectResponse("/products", status_code=303)


@app.get("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/", status_code=303)


@app.get("/products")
def products_page(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    products = db.query(Product).all()
    return templates.TemplateResponse(
        request,
        "products.html",
        {
            "products": products,
            "role_name": role_name(user),
            "user_full_name": user.full_name if user else "Гость"
        }
    )


@app.get("/orders")
def orders_page(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    current_role = role_name(user)
    if current_role not in {"manager", "admin"}:
        raise HTTPException(status_code=403, detail="Доступ запрещен")
    orders = db.query(Order).all()
    return templates.TemplateResponse(
        request,
        "orders.html",
        {
            "orders": orders,
            "role_name": current_role,
            "user_full_name": user.full_name
        }
    )


@app.get("/admin")
def admin_page(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if role_name(user) != "admin":
        raise HTTPException(status_code=403, detail="Доступ запрещен")
    return templates.TemplateResponse(
        request,
        "admin.html",
        {
            "role_name": "admin",
            "user_full_name": user.full_name
        }
    )