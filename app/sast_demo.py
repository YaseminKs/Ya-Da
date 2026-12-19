"""Controlled examples for validating the Semgrep SQL rule."""


def direct_sql_example(connection, title):
    return connection.execute(
        f"SELECT id, title FROM products WHERE title = '{title}'"
    ).fetchall()


def assigned_sql_example(connection, title):
    query = f"SELECT id, title FROM products WHERE title = '{title}'"
    return connection.execute(query).fetchall()