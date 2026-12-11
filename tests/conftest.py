import pytest

from app import db


@pytest.fixture(autouse=True)
def test_database(tmp_path, monkeypatch):
    test_db_path = tmp_path / "test.db"

    monkeypatch.setattr(db, "DB_PATH", test_db_path)

    db.init_db()

    return test_db_path