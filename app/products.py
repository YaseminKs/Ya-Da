
from fastapi import APIRouter

from app.db import get_db_connection
from app.schemas import ProductResponse


router = APIRouter(
    prefix="/api/products",
    tags=["Products"]
)


@router.get("", response_model=list[ProductResponse])
def list_products():
    connection = get_db_connection()

    try:
        rows = connection.execute("""
            SELECT id, title, description, price_cents,
                   category, image_path
            FROM products
            ORDER BY id
        """).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()
