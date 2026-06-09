from datetime import datetime
from decimal import Decimal
from decimal import InvalidOperation

from fastapi import Depends
from fastapi import FastAPI
from fastapi import File
from fastapi import Form
from fastapi import Request
from fastapi import UploadFile
from fastapi.responses import FileResponse
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import func
from sqlalchemy.orm import Session
from starlette.middleware.sessions import SessionMiddleware
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.auth import can_filter_products
from app.auth import can_manage_products
from app.auth import can_view_orders
from app.auth import get_current_user
from app.auth import hash_password
from app.auth import role_name
from app.database import Base
from app.database import engine
from app.database import get_db
from app.flash import pop_flashes
from app.flash import set_flash
from app.import_data import load_import_data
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
from app.services.image_service import delete_product_image
from app.services.image_service import ensure_upload_dir
from app.services.image_service import save_product_image
from app.services.product_service import get_filtered_products
from app.services.product_service import product_in_orders

app = FastAPI(title="ВелоМаркет")
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")
app.add_middleware(
    SessionMiddleware,
    secret_key="SUPER_SECRET_KEY"
)


def template_context(request: Request, db: Session, **extra):
    user = get_current_user(request, db)
    context = {
        "request": request,
        "role_name": role_name(user),
        "user_full_name": user.full_name if user else "Гость",
        "flashes": pop_flashes(request),
        **extra
    }
    return context


@app.on_event("startup")
def startup() -> None:
    Base.metadata.create_all(bind=engine)
    ensure_upload_dir()
    db = next(get_db())
    try:
        load_import_data(db)
    finally:
        db.close()


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    db = next(get_db())
    try:
        if exc.status_code == 403:
            return templates.TemplateResponse(
                request,
                "access_denied.html",
                template_context(request, db, message=exc.detail),
                status_code=403
            )
        return templates.TemplateResponse(
            request,
            "error.html",
            template_context(
                request,
                db,
                title="Ошибка",
                message=exc.detail
            ),
            status_code=exc.status_code
        )
    finally:
        db.close()


@app.get("/")
def login_page(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(
        request,
        "login.html",
        template_context(request, db, error="")
    )


@app.get("/favicon.ico")
def favicon():
    return FileResponse("app/static/img/favicon.ico")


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
            template_context(
                request,
                db,
                error="Неверный логин или пароль. Проверьте данные и попробуйте снова."
            ),
            status_code=400
        )
    request.session.clear()
    request.session["user_id"] = user.user_id
    set_flash(request, "info", f"Добро пожаловать, {user.full_name}!")
    return RedirectResponse("/products", status_code=303)


@app.get("/guest")
def guest_enter(request: Request):
    request.session.clear()
    set_flash(request, "info", "Вы вошли как гость. Доступен только просмотр товаров.")
    return RedirectResponse("/products", status_code=303)


@app.get("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/", status_code=303)


@app.get("/products")
def products_page(
    request: Request,
    search: str = "",
    supplier_id: str = "",
    sort: str = "none",
    db: Session = Depends(get_db)
):
    # Сбрасываем блокировку редактирования при возврате к списку товаров.
    request.session.pop("editing_product_id", None)
    user = get_current_user(request, db)
    current_role = role_name(user)
    suppliers = []
    selected_supplier_id = None
    if can_filter_products(current_role):
        suppliers = db.query(Supplier).order_by(Supplier.supplier_name).all()
        if supplier_id.isdigit():
            selected_supplier_id = int(supplier_id)
        products = get_filtered_products(
            db,
            search_text=search,
            supplier_id=selected_supplier_id,
            sort_order=sort
        )
    else:
        products = db.query(Product).order_by(Product.product_id).all()
    return templates.TemplateResponse(
        request,
        "products.html",
        template_context(
            request,
            db,
            products=products,
            suppliers=suppliers,
            search=search,
            supplier_id=supplier_id,
            sort=sort,
            can_filter=can_filter_products(current_role),
            can_manage=can_manage_products(current_role)
        )
    )


@app.get("/products/add")
def product_add_page(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not can_manage_products(role_name(user)):
        set_flash(
            request,
            "error",
            "Добавление товаров доступно только администратору."
        )
        return RedirectResponse("/products", status_code=303)
    # Не допускаем одновременное редактирование нескольких товаров.
    if request.session.get("editing_product_id"):
        set_flash(
            request,
            "warning",
            "Сначала завершите редактирование открытого товара."
        )
        return RedirectResponse(
            f"/products/{request.session['editing_product_id']}/edit",
            status_code=303
        )
    max_product_id = db.query(func.max(Product.product_id)).scalar() or 0
    next_product_id = max_product_id + 1
    return templates.TemplateResponse(
        request,
        "product_form.html",
        template_context(
            request,
            db,
            product=None,
            next_product_id=next_product_id,
            categories=db.query(Category).order_by(Category.category_name).all(),
            manufacturers=db.query(Manufacturer).order_by(
                Manufacturer.manufacturer_name
            ).all(),
            suppliers=db.query(Supplier).order_by(Supplier.supplier_name).all(),
            units=db.query(Unit).order_by(Unit.unit_name).all(),
            form_mode="add"
        )
    )


@app.get("/products/{product_id}/edit")
def product_edit_page(
    product_id: int,
    request: Request,
    db: Session = Depends(get_db)
):
    user = get_current_user(request, db)
    if not can_manage_products(role_name(user)):
        set_flash(request, "error", "Редактирование доступно только администратору.")
        return RedirectResponse("/products", status_code=303)
    product = db.query(Product).filter(Product.product_id == product_id).first()
    if product is None:
        set_flash(request, "error", "Товар не найден. Выберите товар из списка.")
        return RedirectResponse("/products", status_code=303)
    active_edit_id = request.session.get("editing_product_id")
    if active_edit_id and active_edit_id != product_id:
        set_flash(
            request,
            "warning",
            "Нельзя открыть более одного окна редактирования одновременно."
        )
        return RedirectResponse(f"/products/{active_edit_id}/edit", status_code=303)
    request.session["editing_product_id"] = product_id
    return templates.TemplateResponse(
        request,
        "product_form.html",
        template_context(
            request,
            db,
            product=product,
            next_product_id=product.product_id,
            categories=db.query(Category).order_by(Category.category_name).all(),
            manufacturers=db.query(Manufacturer).order_by(
                Manufacturer.manufacturer_name
            ).all(),
            suppliers=db.query(Supplier).order_by(Supplier.supplier_name).all(),
            units=db.query(Unit).order_by(Unit.unit_name).all(),
            form_mode="edit"
        )
    )


def parse_decimal_field(value: str, field_label: str) -> Decimal:
    try:
        decimal_value = Decimal(value.replace(",", "."))
    except (InvalidOperation, AttributeError):
        raise ValueError(
            f"Поле «{field_label}» должно содержать корректное число."
        )
    if decimal_value < 0:
        raise ValueError(f"Поле «{field_label}» не может быть отрицательным.")
    return decimal_value


def parse_int_field(value: str, field_label: str) -> int:
    try:
        int_value = int(value)
    except (TypeError, ValueError):
        raise ValueError(
            f"Поле «{field_label}» должно содержать целое число."
        )
    if int_value < 0:
        raise ValueError(f"Поле «{field_label}» не может быть отрицательным.")
    return int_value


@app.post("/products/save")
async def product_save(
    request: Request,
    form_mode: str = Form(...),
    product_id: str = Form(""),
    product_name: str = Form(...),
    category_id: int = Form(...),
    description: str = Form(""),
    manufacturer_id: int = Form(...),
    supplier_id: int = Form(...),
    unit_id: int = Form(...),
    price: str = Form(...),
    stock_quantity: str = Form(...),
    discount: str = Form("0"),
    image_file: UploadFile | None = File(None),
    db: Session = Depends(get_db)
):
    user = get_current_user(request, db)
    if not can_manage_products(role_name(user)):
        set_flash(request, "error", "Сохранение товаров доступно только администратору.")
        return RedirectResponse("/products", status_code=303)
    try:
        parsed_price = parse_decimal_field(price, "Цена")
        parsed_stock = parse_int_field(stock_quantity, "Количество на складе")
        parsed_discount = parse_int_field(discount, "Скидка")
        if parsed_discount > 100:
            raise ValueError("Скидка не может превышать 100%.")
        if not product_name.strip():
            raise ValueError("Укажите наименование товара.")
    except ValueError as error:
        set_flash(request, "error", str(error))
        if form_mode == "edit" and product_id.isdigit():
            return RedirectResponse(f"/products/{product_id}/edit", status_code=303)
        return RedirectResponse("/products/add", status_code=303)
    image_path = None
    if image_file and image_file.filename:
        try:
            image_path = save_product_image(image_file)
        except ValueError as error:
            set_flash(request, "error", str(error))
            if form_mode == "edit" and product_id.isdigit():
                return RedirectResponse(f"/products/{product_id}/edit", status_code=303)
            return RedirectResponse("/products/add", status_code=303)
    if form_mode == "add":
        db.add(Product(
            category_id=category_id,
            manufacturer_id=manufacturer_id,
            supplier_id=supplier_id,
            unit_id=unit_id,
            product_name=product_name.strip(),
            description=description.strip(),
            price=parsed_price,
            discount=parsed_discount,
            image_path=image_path,
            stock_quantity=parsed_stock
        ))
        set_flash(request, "info", "Товар успешно добавлен.")
    else:
        if not product_id.isdigit():
            set_flash(request, "error", "Некорректный идентификатор товара.")
            return RedirectResponse("/products", status_code=303)
        product = db.query(Product).filter(
            Product.product_id == int(product_id)
        ).first()
        if product is None:
            set_flash(request, "error", "Товар не найден.")
            return RedirectResponse("/products", status_code=303)
        if image_path:
            delete_product_image(product.image_path)
            product.image_path = image_path
        product.category_id = category_id
        product.manufacturer_id = manufacturer_id
        product.supplier_id = supplier_id
        product.unit_id = unit_id
        product.product_name = product_name.strip()
        product.description = description.strip()
        product.price = parsed_price
        product.discount = parsed_discount
        product.stock_quantity = parsed_stock
        set_flash(request, "info", "Данные товара успешно обновлены.")
    request.session.pop("editing_product_id", None)
    db.commit()
    return RedirectResponse("/products", status_code=303)


@app.post("/products/{product_id}/delete")
def product_delete(
    product_id: int,
    request: Request,
    db: Session = Depends(get_db)
):
    user = get_current_user(request, db)
    if not can_manage_products(role_name(user)):
        set_flash(request, "error", "Удаление товаров доступно только администратору.")
        return RedirectResponse("/products", status_code=303)
    product = db.query(Product).filter(Product.product_id == product_id).first()
    if product is None:
        set_flash(request, "error", "Товар не найден.")
        return RedirectResponse("/products", status_code=303)
    if product_in_orders(db, product_id):
        set_flash(
            request,
            "warning",
            "Нельзя удалить товар, который присутствует в заказе."
        )
        return RedirectResponse("/products", status_code=303)
    delete_product_image(product.image_path)
    db.delete(product)
    db.commit()
    request.session.pop("editing_product_id", None)
    set_flash(request, "info", "Товар успешно удалён.")
    return RedirectResponse("/products", status_code=303)


@app.get("/orders")
def orders_page(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    current_role = role_name(user)
    if not can_view_orders(current_role):
        from fastapi import HTTPException
        raise HTTPException(
            status_code=403,
            detail="Просмотр заказов доступен только менеджеру и администратору."
        )
    orders = db.query(Order).order_by(Order.order_id).all()
    return templates.TemplateResponse(
        request,
        "orders.html",
        template_context(
            request,
            db,
            orders=orders,
            can_manage=can_manage_products(current_role)
        )
    )


@app.get("/orders/add")
def order_add_page(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not can_manage_products(role_name(user)):
        set_flash(request, "error", "Добавление заказов доступно только администратору.")
        return RedirectResponse("/orders", status_code=303)
    return templates.TemplateResponse(
        request,
        "order_form.html",
        template_context(
            request,
            db,
            order=None,
            statuses=db.query(OrderStatus).order_by(OrderStatus.status_id).all(),
            customers=db.query(User).join(Role).filter(
                Role.role_name == "client"
            ).all(),
            managers=db.query(User).join(Role).filter(
                Role.role_name == "manager"
            ).all(),
            form_mode="add"
        )
    )


@app.get("/orders/{order_id}/edit")
def order_edit_page(
    order_id: int,
    request: Request,
    db: Session = Depends(get_db)
):
    user = get_current_user(request, db)
    if not can_manage_products(role_name(user)):
        set_flash(request, "error", "Редактирование заказов доступно только администратору.")
        return RedirectResponse("/orders", status_code=303)
    order = db.query(Order).filter(Order.order_id == order_id).first()
    if order is None:
        set_flash(request, "error", "Заказ не найден.")
        return RedirectResponse("/orders", status_code=303)
    return templates.TemplateResponse(
        request,
        "order_form.html",
        template_context(
            request,
            db,
            order=order,
            statuses=db.query(OrderStatus).order_by(OrderStatus.status_id).all(),
            customers=db.query(User).join(Role).filter(
                Role.role_name == "client"
            ).all(),
            managers=db.query(User).join(Role).filter(
                Role.role_name == "manager"
            ).all(),
            form_mode="edit"
        )
    )


@app.post("/orders/save")
def order_save(
    request: Request,
    form_mode: str = Form(...),
    order_id: str = Form(""),
    order_article: str = Form(...),
    status_id: int = Form(...),
    pickup_address: str = Form(...),
    customer_id: int = Form(...),
    manager_id: str = Form(""),
    delivery_date: str = Form(""),
    db: Session = Depends(get_db)
):
    user = get_current_user(request, db)
    if not can_manage_products(role_name(user)):
        set_flash(request, "error", "Сохранение заказов доступно только администратору.")
        return RedirectResponse("/orders", status_code=303)
    if not order_article.strip():
        set_flash(request, "error", "Укажите артикул заказа.")
        return RedirectResponse("/orders", status_code=303)
    if not pickup_address.strip():
        set_flash(request, "error", "Укажите адрес пункта выдачи.")
        return RedirectResponse("/orders", status_code=303)
    parsed_delivery_date = None
    if delivery_date.strip():
        try:
            parsed_delivery_date = datetime.strptime(
                delivery_date.strip(),
                "%Y-%m-%d"
            )
        except ValueError:
            set_flash(
                request,
                "error",
                "Дата выдачи должна быть в формате ГГГГ-ММ-ДД."
            )
            if form_mode == "edit" and order_id.isdigit():
                return RedirectResponse(f"/orders/{order_id}/edit", status_code=303)
            return RedirectResponse("/orders/add", status_code=303)
    manager_value = int(manager_id) if manager_id.isdigit() else None
    if form_mode == "add":
        existing_order = db.query(Order).filter(
            Order.order_article == order_article.strip()
        ).first()
        if existing_order is not None:
            set_flash(request, "error", "Заказ с таким артикулом уже существует.")
            return RedirectResponse("/orders/add", status_code=303)
        db.add(Order(
            order_article=order_article.strip(),
            status_id=status_id,
            pickup_address=pickup_address.strip(),
            customer_id=customer_id,
            manager_id=manager_value,
            delivery_date=parsed_delivery_date
        ))
        set_flash(request, "info", "Заказ успешно добавлен.")
    else:
        if not order_id.isdigit():
            set_flash(request, "error", "Некорректный идентификатор заказа.")
            return RedirectResponse("/orders", status_code=303)
        order = db.query(Order).filter(Order.order_id == int(order_id)).first()
        if order is None:
            set_flash(request, "error", "Заказ не найден.")
            return RedirectResponse("/orders", status_code=303)
        duplicate_order = db.query(Order).filter(
            Order.order_article == order_article.strip(),
            Order.order_id != int(order_id)
        ).first()
        if duplicate_order is not None:
            set_flash(request, "error", "Заказ с таким артикулом уже существует.")
            return RedirectResponse(f"/orders/{order_id}/edit", status_code=303)
        order.order_article = order_article.strip()
        order.status_id = status_id
        order.pickup_address = pickup_address.strip()
        order.customer_id = customer_id
        order.manager_id = manager_value
        order.delivery_date = parsed_delivery_date
        set_flash(request, "info", "Данные заказа успешно обновлены.")
    db.commit()
    return RedirectResponse("/orders", status_code=303)


@app.post("/orders/{order_id}/delete")
def order_delete(
    order_id: int,
    request: Request,
    db: Session = Depends(get_db)
):
    user = get_current_user(request, db)
    if not can_manage_products(role_name(user)):
        set_flash(request, "error", "Удаление заказов доступно только администратору.")
        return RedirectResponse("/orders", status_code=303)
    order = db.query(Order).filter(Order.order_id == order_id).first()
    if order is None:
        set_flash(request, "error", "Заказ не найден.")
        return RedirectResponse("/orders", status_code=303)
    db.delete(order)
    db.commit()
    set_flash(request, "info", "Заказ успешно удалён.")
    return RedirectResponse("/orders", status_code=303)
