import re
from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app

ROOT = Path(__file__).resolve().parent.parent


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def listed_products():
    """(title, price, category, image) of every line in js/products.js"""
    return re.findall(
        r"\{ title: '([^']+)', price: (\d+), category: '(\w+)', image: '([^']+)'",
        read("js/products.js"),
    )


def test_products_page():
    with TestClient(app) as client:
        response = client.get("/products.html")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    assert 'id="shopGrid"' in response.text
    assert 'src="js/products.js"' in response.text


def test_main_page_links_to_products():
    with TestClient(app) as client:
        home = client.get("/")

    assert 'href="products.html"' in home.text


def test_every_product_photo_is_listed_once():
    listed = sorted(image for _, _, _, image in listed_products())
    photos = sorted(
        path.relative_to(ROOT).as_posix()
        for path in (ROOT / "assets/products").rglob("*.webp")
    )

    assert listed == photos


def test_product_category_matches_photo_folder_and_filter():
    page = read("products.html")

    for title, _, category, image in listed_products():
        assert image.startswith(f"assets/products/{category}/"), title
        assert f'data-category="{category}"' in page, title


def test_main_page_prices_match_the_product_list():
    prices = {title: price for title, price, _, _ in listed_products()}
    shown = re.findall(
        r"title: '([^']+)',\s+price: '\$(\d+) USD'", read("js/main.js")
    ) + re.findall(
        r'class="duo-name">([^<]+)</span><span class="duo-price">\$(\d+)<',
        read("index.html"),
    )

    assert len(shown) == 6
    for title, price in shown:
        assert prices[title] == price, title
