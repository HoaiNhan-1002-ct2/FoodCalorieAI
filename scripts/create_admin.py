
import getpass

from pydantic import EmailStr, TypeAdapter, ValidationError
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from backend.core.database import SessionLocal
from backend.core.security import hash_password
from backend.models.user import User


def create_admin():
    print("=== TAO TAI KHOAN ADMIN FOODCALORIEAI ===")

    full_name = input("Ho ten Admin: ").strip()
    email_input = input("Email Admin: ").strip().lower()

    if len(full_name) < 2 or len(full_name) > 100:
        print("Ho ten phai tu 2 den 100 ky tu.")
        return

    try:
        email = str(
            TypeAdapter(EmailStr).validate_python(email_input)
        )
    except ValidationError:
        print("Email khong hop le.")
        return

    password = getpass.getpass("Mat khau Admin: ")
    confirm_password = getpass.getpass("Nhap lai mat khau: ")

    if len(password) < 12 or len(password) > 128:
        print("Mat khau phai tu 12 den 128 ky tu.")
        return

    if password != confirm_password:
        print("Hai mat khau khong trung khop.")
        return

    with SessionLocal() as db:
        existing = db.scalar(
            select(User).where(User.email == email)
        )

        if existing is not None:
            print("Email da ton tai. Khong thay doi quyen tai khoan.")
            return

        admin = User(
            full_name=full_name,
            email=email,
            password_hash=hash_password(password),
            role="admin",
            is_active=True,
        )

        db.add(admin)

        try:
            db.commit()
            db.refresh(admin)
        except IntegrityError:
            db.rollback()
            print("Khong the tao Admin: email da ton tai.")
            return

        print("\nTao Admin thanh cong!")
        print("ID:", admin.id)
        print("Email:", admin.email)
        print("Role:", admin.role)


if __name__ == "__main__":
    create_admin()
