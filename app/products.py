
from fastapi import APIRouter

from app.db import get_db_connection
from app.schemas import ProductResponse


router = APIRouter(
    prefix="/api/products",
    tags=["Products"]
)


@router.get("", response_model=list[ProductResponse])
def list_products(q: str | None = None):
    connection = get_db_connection()

    try:
        search = (q or "").strip()

        if search:
            rows = connection.execute(
                """
                SELECT id, title, description, price_cents,
                       category, image_path
                FROM products
                WHERE instr(LOWER(title), LOWER(?)) > 0
                ORDER BY id
                """,
                (search,)
            ).fetchall()

        else:
            rows = connection.execute("""
                SELECT id, title, description, price_cents,
                       category, image_path
                FROM products
                ORDER BY id
            """).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()
