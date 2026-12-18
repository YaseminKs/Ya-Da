
import sqlite3

import pytest
from fastapi.testclient import TestClient

from app.db import get_db_connection, init_db
from app.main import app
from app.seed_products import PRODUCTS, seed_products


client = TestClient(app)


def insert_product(
    title="Test Product",
    price_cents=10000,
    image_path="assets/test.webp"
):
    connection = get_db_connection()

    try:
        with connection:
            cursor = connection.execute(
                """
                INSERT INTO products (
                    title, description, price_cents,
                    category, image_path
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    title,
                    "Test description",
                    price_cents,
                    "clothing",
                    image_path
                )
            )

            return cursor.lastrowid

    finally:
        connection.close()


# PROD-01: Empty product table
def test_empty_product_list():
    response = client.get("/api/products")

    assert response.status_code == 200
    assert response.json() == []


# PROD-02: Correct product response
def test_retrieve_product():
    product_id = insert_product()

    response = client.get("/api/products")

    assert response.status_code == 200
    assert response.json() == [
        {
            "id": product_id,
            "title": "Test Product",
            "description": "Test description",
            "price_cents": 10000,
            "category": "clothing",
            "image_path": "assets/test.webp"
        }
    ]


# PROD-03: Correct ordering
def test_products_ordered_by_id():
    first_id = insert_product(
        title="First Product",
        image_path="assets/first.webp"
    )

    second_id = insert_product(
        title="Second Product",
        image_path="assets/second.webp"
    )

    response = client.get("/api/products")

    assert response.status_code == 200
    assert [p["id"] for p in response.json()] == [
        first_id,
        second_id
    ]


# PROD-04: Reject negative price
def test_reject_negative_price():
    with pytest.raises(sqlite3.IntegrityError):
        insert_product(price_cents=-1)


# PROD-05: Accept zero price
def test_accept_zero_price():
    insert_product(price_cents=0)

    response = client.get("/api/products")

    assert response.status_code == 200
    assert response.json()[0]["price_cents"] == 0


# PROD-06: Reject fractional cents
def test_reject_fractional_price():
    with pytest.raises(sqlite3.IntegrityError):
        insert_product(price_cents=10.5)


# PROD-07: Reject missing title
def test_reject_null_title():
    with pytest.raises(sqlite3.IntegrityError):
        insert_product(title=None)


# PROD-08: Reject duplicate image path
def test_reject_duplicate_image_path():
    insert_product()

    with pytest.raises(sqlite3.IntegrityError):
        insert_product(title="Another Product")


# PROD-09: Seed all products
def test_seed_all_products():
    added, total = seed_products()

    assert len(PRODUCTS) == 21
    assert added == 21
    assert total == 21

    response = client.get("/api/products")

    assert response.status_code == 200

    actual = [
        (
            p["title"],
            p["description"],
            p["price_cents"],
            p["category"],
            p["image_path"]
        )
        for p in response.json()
    ]

    assert actual == PRODUCTS


# PROD-10: Seed idempotency
def test_seed_does_not_duplicate_products():
    assert seed_products() == (21, 21)

    before = client.get("/api/products").json()

    assert seed_products() == (0, 21)

    after = client.get("/api/products").json()

    assert len(after) == 21
    assert before == after


# PROD-11: Preserve existing data
def test_init_db_preserves_products():
    insert_product()

    before = client.get("/api/products").json()

    init_db()
    init_db()

    after = client.get("/api/products").json()

    assert len(after) == 1
    assert before == after


# Search test data
@pytest.fixture
def search_products():
    insert_product(
        title="Camel Coat",
        image_path="assets/camel.webp"
    )

    insert_product(
        title="Burgundy Coat",
        image_path="assets/burgundy.webp"
    )

    insert_product(
        title="Leather Bag",
        image_path="assets/bag.webp"
    )


# SEARCH-01: Normal search
def test_search_matching_products(search_products):
    response = client.get(
        "/api/products", params={"q": "coat"}
    )

    assert response.status_code == 200
    assert [p["title"] for p in response.json()] == [
        "Camel Coat",
        "Burgundy Coat"
    ]


# SEARCH-02: Case-insensitive search
def test_search_case_insensitive(search_products):
    response = client.get(
        "/api/products", params={"q": "COAT"}
    )

    assert response.status_code == 200
    assert len(response.json()) == 2


# SEARCH-03: Empty search
def test_search_empty_query(search_products):
    response = client.get(
        "/api/products", params={"q": ""}
    )

    assert response.status_code == 200
    assert len(response.json()) == 3


# SEARCH-04: Whitespace-only search
def test_search_whitespace_query(search_products):
    response = client.get(
        "/api/products", params={"q": "   "}
    )

    assert response.status_code == 200
    assert len(response.json()) == 3


# SEARCH-05: No matching products
def test_search_no_matches(search_products):
    response = client.get(
        "/api/products", params={"q": "nonexistent"}
    )

    assert response.status_code == 200
    assert response.json() == []


# SEARCH-06: Leading and trailing whitespace
def test_search_trimmed_query(search_products):
    response = client.get(
        "/api/products", params={"q": "  coat  "}
    )

    assert response.status_code == 200
    assert len(response.json()) == 2


# SEARCH-07: Special characters
@pytest.mark.parametrize("query", ["%", "_", "'", '"'])
def test_search_special_characters(search_products, query):
    response = client.get(
        "/api/products", params={"q": query}
    )

    assert response.status_code == 200
    assert response.json() == []


# SEARCH-08: SQL injection resistance
def test_search_sql_injection(search_products):
    response = client.get(
        "/api/products",
        params={"q": "' OR 1=1 --"}
    )

    assert response.status_code == 200
    assert response.json() == []

    normal_response = client.get("/api/products")

    assert normal_response.status_code == 200
    assert len(normal_response.json()) == 3


# SEARCH-09: Search with an empty database
def test_search_empty_database():
    response = client.get(
        "/api/products", params={"q": "coat"}
    )

    assert response.status_code == 200
    assert response.json() == []

