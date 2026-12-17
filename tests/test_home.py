from fastapi.testclient import TestClient

from app.main import app


def test_home_page():
    with TestClient(app) as client:
        response = client.get("/")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    assert "ya da" in response.text.lower()


def test_login_page():
    with TestClient(app) as client:
        response = client.get("/login.html")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    assert 'id="authForm"' in response.text


def test_home_and_login_pages_link_to_each_other():
    with TestClient(app) as client:
        home = client.get("/index.html")
        login = client.get("/login.html")

    assert home.status_code == 200
    assert 'href="login.html"' in home.text
    assert 'href="index.html"' in login.text
