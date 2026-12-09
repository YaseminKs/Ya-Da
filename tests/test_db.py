from app import db


def test_database_isolation(test_database):
    assert db.DB_PATH == test_database
    assert db.DB_PATH != db.DATA_DIR / "ya_da.db"
    assert test_database.exists()


def test_users_table_exists():
    connection = db.get_db_connection()

    try:
        result = connection.execute(
            "SELECT name FROM sqlite_master "
            "WHERE type = 'table' AND name = ?",
            ("users",)
        ).fetchone()

        assert result is not None
        assert result["name"] == "users"

    finally:
        connection.close()


def test_database_initially_empty():
    connection = db.get_db_connection()

    try:
        result = connection.execute(
            "SELECT COUNT(*) FROM users"
        ).fetchone()

        assert result[0] == 0

    finally:
        connection.close()