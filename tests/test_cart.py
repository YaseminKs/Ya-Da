
import sqlite3

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app import db


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


def create_user(client, email):
    credentials = {
        "email": email,
        "password": "TestPassword123"
    }

    registration = client.post(
        "/auth/register", json=credentials
    )
    assert registration.status_code == 201

    login = client.post(
        "/auth/login", json=credentials
    )
    assert login.status_code == 200

    return login.json()


def auth_headers(user):
    return {
        "Authorization": f"Bearer {user['access_token']}"
    }


@pytest.fixture
def user_a(client):
    return create_user(client, "cart-a@example.com")


@pytest.fixture
def user_b(client):
    return create_user(client, "cart-b@example.com")


@pytest.fixture
def product():
    connection = db.get_db_connection()

    try:
        cursor = connection.execute(
            """
            INSERT INTO products
                (title, description, price_cents,
                 category, image_path)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                "Camel Coat",
                "Test product",
                52000,
                "clothing",
                "assets/test-coat.webp"
            )
        )

        product_id = cursor.lastrowid
        connection.commit()
        return product_id

    finally:
        connection.close()


def add_item(client, user, product_id, quantity=1):
    return client.post(
        "/api/cart/items",
        headers=auth_headers(user),
        json={
            "product_id": product_id,
            "quantity": quantity
        }
    )


# ==========================================
# Functional Testing
# ==========================================

def test_empty_cart(client, user_a):
    response = client.get(
        "/api/cart",
        headers=auth_headers(user_a)
    )

    assert response.status_code == 200
    assert response.json() == {
        "items": [],
        "total_quantity": 0,
        "total_cents": 0
    }


def test_add_product(client, user_a, product):
    response = add_item(client, user_a, product)

    assert response.status_code == 200

    data = response.json()

    assert data["total_quantity"] == 1
    assert data["total_cents"] == 52000
    assert data["items"][0]["product_id"] == product
    assert data["items"][0]["quantity"] == 1


def test_add_same_product_increases_quantity(
    client, user_a, product
):
    first = add_item(client, user_a, product)
    assert first.status_code == 200

    response = add_item(client, user_a, product, 2)

    assert response.status_code == 200

    data = response.json()

    assert len(data["items"]) == 1
    assert data["items"][0]["quantity"] == 3
    assert data["total_quantity"] == 3
    assert data["total_cents"] == 156000


def test_cart_persistence(client, user_a, product):
    added = add_item(client, user_a, product, 2)
    assert added.status_code == 200

    response = client.get(
        "/api/cart",
        headers=auth_headers(user_a)
    )

    assert response.status_code == 200
    assert response.json() == added.json()

    connection = db.get_db_connection()

    try:
        row = connection.execute(
            """
            SELECT quantity FROM cart_items
            WHERE user_id = ? AND product_id = ?
            """,
            (user_a["id"], product)
        ).fetchone()

        assert row["quantity"] == 2

    finally:
        connection.close()


def test_remove_product(client, user_a, product):
    added = add_item(client, user_a, product, 2)
    assert added.status_code == 200

    response = client.delete(
        f"/api/cart/items/{product}",
        headers=auth_headers(user_a)
    )

    assert response.status_code == 200
    assert response.json()["items"] == []
    assert response.json()["total_quantity"] == 0
    assert response.json()["total_cents"] == 0

    cart = client.get(
        "/api/cart", headers=auth_headers(user_a)
    )
    assert cart.status_code == 200
    assert cart.json()["items"] == []


def test_add_nonexistent_product(client, user_a):
    response = add_item(client, user_a, 999999)

    assert response.status_code == 404


def test_remove_nonexistent_item(
    client, user_a, product
):
    response = client.delete(
        f"/api/cart/items/{product}",
        headers=auth_headers(user_a)
    )

    assert response.status_code == 404


# ==========================================
# Authentication and Authorization
# ==========================================

@pytest.mark.parametrize(
    "method, path, body",
    [
        ("GET", "/api/cart", None),
        ("POST", "/api/cart/items",
         {"product_id": 1, "quantity": 1}),
        ("DELETE", "/api/cart/items/1", None)
    ]
)
def test_cart_requires_authentication(
    client, method, path, body
):
    response = client.request(
        method, path, json=body
    )

    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"


def test_cart_rejects_invalid_token(client):
    response = client.get(
        "/api/cart",
        headers={"Authorization": "Bearer invalid-token"}
    )

    assert response.status_code == 401


def test_cart_rejects_revoked_session(
    client, user_a
):
    headers = auth_headers(user_a)

    logout = client.post(
        "/auth/logout", headers=headers
    )
    assert logout.status_code == 200

    response = client.get(
        "/api/cart", headers=headers
    )

    assert response.status_code == 401


# ==========================================
# User Isolation Testing
# ==========================================

def test_users_have_separate_carts(
    client, user_a, user_b, product
):
    added = add_item(client, user_a, product, 2)
    assert added.status_code == 200

    cart_b = client.get(
        "/api/cart",
        headers=auth_headers(user_b)
    )

    assert cart_b.status_code == 200
    assert cart_b.json()["items"] == []


def test_user_cannot_delete_another_users_item(
    client, user_a, user_b, product
):
    added = add_item(client, user_a, product, 2)
    assert added.status_code == 200

    response = client.delete(
        f"/api/cart/items/{product}",
        headers=auth_headers(user_b)
    )

    assert response.status_code == 404

    cart_a = client.get(
        "/api/cart",
        headers=auth_headers(user_a)
    )

    assert cart_a.status_code == 200
    assert cart_a.json() == added.json()


def test_same_product_in_independent_carts(
    client, user_a, user_b, product
):
    first = add_item(client, user_a, product, 2)
    second = add_item(client, user_b, product, 5)

    assert first.status_code == 200
    assert second.status_code == 200

    removed = client.delete(
        f"/api/cart/items/{product}",
        headers=auth_headers(user_b)
    )
    assert removed.status_code == 200
    assert removed.json()["items"] == []

    cart_a = client.get(
        "/api/cart",
        headers=auth_headers(user_a)
    )

    assert cart_a.status_code == 200
    assert cart_a.json()["total_quantity"] == 2
    assert cart_a.json()["total_cents"] == 104000


# ==========================================
# Input Validation and Price Tampering
# ==========================================

@pytest.mark.parametrize(
    "quantity, expected_status",
    [
        (0, 422),
        (1, 200),
        (2, 200),
        (9998, 200),
        (9999, 200),
        (10000, 422)
    ]
)
def test_quantity_boundaries(
    client, user_a, product,
    quantity, expected_status
):
    response = add_item(
        client, user_a, product, quantity
    )

    assert response.status_code == expected_status


@pytest.mark.parametrize(
    "quantity",
    [-1, 1.5, "2", True, None]
)
def test_invalid_quantity(
    client, user_a, product, quantity
):
    response = add_item(
        client, user_a, product, quantity
    )

    assert response.status_code == 422


def test_accumulated_quantity_limit(
    client, user_a, product
):
    first = add_item(client, user_a, product, 9999)
    assert first.status_code == 200

    response = add_item(client, user_a, product, 1)

    assert response.status_code == 422

    cart = client.get(
        "/api/cart",
        headers=auth_headers(user_a)
    )

    assert cart.status_code == 200
    assert cart.json()["total_quantity"] == 9999


@pytest.mark.parametrize(
    "field, value",
    [
        ("price_cents", 1),
        ("user_id", 999999),
        ("total_cents", 0)
    ]
)
def test_reject_manipulated_cart_payload(
    client, user_a, product, field, value
):
    response = client.post(
        "/api/cart/items",
        headers=auth_headers(user_a),
        json={
            "product_id": product,
            "quantity": 1,
            field: value
        }
    )

    assert response.status_code == 422

    cart = client.get(
        "/api/cart",
        headers=auth_headers(user_a)
    )

    assert cart.status_code == 200
    assert cart.json()["items"] == []


def test_price_is_read_from_database(
    client, user_a, product
):
    added = add_item(client, user_a, product, 2)
    assert added.status_code == 200

    connection = db.get_db_connection()

    try:
        connection.execute(
            """
            UPDATE products
            SET price_cents = ?
            WHERE id = ?
            """,
            (45000, product)
        )
        connection.commit()

    finally:
        connection.close()

    response = client.get(
        "/api/cart",
        headers=auth_headers(user_a)
    )

    assert response.status_code == 200

    data = response.json()

    assert data["items"][0]["price_cents"] == 45000
    assert data["items"][0]["subtotal_cents"] == 90000
    assert data["total_cents"] == 90000


# ==========================================
# Database Integrity Testing
# ==========================================

@pytest.mark.parametrize("quantity", [0, -1, 1.5])
def test_database_rejects_invalid_quantity(
    user_a, product, quantity
):
    connection = db.get_db_connection()

    try:
        with pytest.raises(sqlite3.IntegrityError):
            connection.execute(
                """
                INSERT INTO cart_items
                    (user_id, product_id, quantity)
                VALUES (?, ?, ?)
                """,
                (user_a["id"], product, quantity)
            )

    finally:
        connection.close()


def test_database_rejects_duplicate_cart_item(
    client, user_a, product
):
    added = add_item(client, user_a, product)
    assert added.status_code == 200

    connection = db.get_db_connection()

    try:
        with pytest.raises(sqlite3.IntegrityError):
            connection.execute(
                """
                INSERT INTO cart_items
                    (user_id, product_id, quantity)
                VALUES (?, ?, ?)
                """,
                (user_a["id"], product, 1)
            )

    finally:
        connection.close()


@pytest.mark.parametrize("missing", ["user", "product"])
def test_cart_foreign_key_constraints(
    user_a, product, missing
):
    connection = db.get_db_connection()

    user_id = 999999 if missing == "user" else user_a["id"]
    product_id = 999999 if missing == "product" else product

    try:
        with pytest.raises(sqlite3.IntegrityError):
            connection.execute(
                """
                INSERT INTO cart_items
                    (user_id, product_id, quantity)
                VALUES (?, ?, ?)
                """,
                (user_id, product_id, 1)
            )

    finally:
        connection.close()


@pytest.mark.parametrize("parent", ["user", "product"])
def test_cart_cascade_deletion(
    client, user_a, product, parent
):
    added = add_item(client, user_a, product)
    assert added.status_code == 200

    connection = db.get_db_connection()

    try:
        if parent == "user":
            connection.execute(
                "DELETE FROM users WHERE id = ?",
                (user_a["id"],)
            )
        else:
            connection.execute(
                "DELETE FROM products WHERE id = ?",
                (product,)
            )

        connection.commit()

        count = connection.execute(
            "SELECT COUNT(*) FROM cart_items"
        ).fetchone()[0]

        assert count == 0

    finally:
        connection.close()
