
import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from sqlalchemy.orm import sessionmaker

# Thư mục gốc dự án FoodCalorieAI
BASE_DIR = Path(__file__).resolve().parents[2]

# Đọc biến môi trường từ file .env
load_dotenv(BASE_DIR / ".env")

# Cấu hình MySQL
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_NAME = os.getenv("DB_NAME", "foodcalorieai")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")

if not DB_USER or DB_PASSWORD is None:
    raise RuntimeError(
        "Chưa cấu hình DB_USER hoặc DB_PASSWORD trong file .env"
    )

# URL kết nối MySQL
DATABASE_URL = URL.create(
    drivername="mysql+pymysql",
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=DB_PORT,
    database=DB_NAME,
    query={"charset": "utf8mb4"},
)

# Tạo Engine kết nối
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=3600,
)

# Tạo Session
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

# Dependency cho FastAPI
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Kiểm tra kết nối MySQL
def test_database_connection():
    with engine.connect() as connection:
        database_name = connection.execute(
            text("SELECT DATABASE()")
        ).scalar()

        tables = connection.execute(
            text("SHOW TABLES")
        ).fetchall()

        return {
            "status": "connected",
            "database": database_name,
            "total_tables": len(tables),
            "tables": [row[0] for row in tables],
        }
