
from fastapi import APIRouter, Depends, HTTPException

from app.auth import get_current_user
from app.db import get_db_connection
from app.schemas import CartItemCreate, CartResponse


router = APIRouter(prefix="/api/cart", tags=["Shopping Cart"])


def read_cart(connection, user_id: int):
    rows = connection.execute(
        """
        SELECT
            p.id AS product_id,
            p.title,
            p.image_path,
            p.price_cents,
            c.quantity
        FROM cart_items AS c
        JOIN products AS p ON p.id = c.product_id
        WHERE c.user_id = ?
        ORDER BY p.id
        """,
        (user_id,)
    ).fetchall()

    items = []

    for row in rows:
        item = dict(row)
        item["subtotal_cents"] = (
            item["price_cents"] * item["quantity"]
        )
        items.append(item)

    return {
        "items": items,
        "total_quantity": sum(
            item["quantity"] for item in items
        ),
        "total_cents": sum(
            item["subtotal_cents"] for item in items
        )
    }


@router.get("", response_model=CartResponse)
def get_cart(
    current_user: dict = Depends(get_current_user)
):
    connection = get_db_connection()

    try:
        return read_cart(connection, current_user["id"])
    finally:
        connection.close()


@router.post("/items", response_model=CartResponse)
def add_cart_item(
    item: CartItemCreate,
    current_user: dict = Depends(get_current_user)
):
    connection = get_db_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        product = connection.execute(
            "SELECT id FROM products WHERE id = ?",
            (item.product_id,)
        ).fetchone()

        if product is None:
            raise HTTPException(
                status_code=404,
                detail="Product not found"
            )

        existing = connection.execute(
            """
            SELECT quantity
            FROM cart_items
            WHERE user_id = ? AND product_id = ?
            """,
            (current_user["id"], item.product_id)
        ).fetchone()

        new_quantity = item.quantity + (
            existing["quantity"] if existing else 0
        )

        if new_quantity > 9999:
            raise HTTPException(
                status_code=422,
                detail="Maximum cart quantity exceeded"
            )

        connection.execute(
            """
            INSERT INTO cart_items
                (user_id, product_id, quantity)
            VALUES (?, ?, ?)
            ON CONFLICT(user_id, product_id)
            DO UPDATE SET quantity = excluded.quantity
            """,
            (
                current_user["id"],
                item.product_id,
                new_quantity
            )
        )

        result = read_cart(connection, current_user["id"])
        connection.commit()
        return result

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


@router.delete(
    "/items/{product_id}",
    response_model=CartResponse
)
def remove_cart_item(
    product_id: int,
    current_user: dict = Depends(get_current_user)
):
    if not 1 <= product_id <= 9223372036854775807:
        raise HTTPException(
            status_code=422,
            detail="Invalid product ID"
        )

    connection = get_db_connection()

    try:
        cursor = connection.execute(
            """
            DELETE FROM cart_items
            WHERE user_id = ? AND product_id = ?
            """,
            (current_user["id"], product_id)
        )

        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=404,
                detail="Cart item not found"
            )

        result = read_cart(connection, current_user["id"])
        connection.commit()
        return result

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
