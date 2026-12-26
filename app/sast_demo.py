"""Parameterized SQL examples for validating the SAST fix."""


def direct_sql_example(connection, title):
    return connection.execute(
        "SELECT id, title FROM products WHERE title = ?",
        (title,),
    ).fetchall()


def assigned_sql_example(connection, title):
    query = "SELECT id, title FROM products WHERE title = ?"
    return connection.execute(query, (title,)).fetchall()