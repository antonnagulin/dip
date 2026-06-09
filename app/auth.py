from hashlib import sha256

from fastapi import Request
from sqlalchemy.orm import Session

from app.models.user import User


def hash_password(plain_text: str) -> str:
    return sha256(plain_text.encode("utf-8")).hexdigest()


def get_current_user(request: Request, db: Session) -> User | None:
    user_id = request.session.get("user_id")
    if not user_id:
        return None
    return db.query(User).filter(User.user_id == user_id).first()


def role_name(user: User | None) -> str:
    if user is None:
        return "guest"
    return user.role.role_name


def can_manage_products(role: str) -> bool:
    return role == "admin"


def can_view_orders(role: str) -> bool:
    return role in {"manager", "admin"}


def can_filter_products(role: str) -> bool:
    return role in {"manager", "admin"}
