<<<<<<< HEAD
"""Parameterized SQL examples for validating the SAST fix."""
=======
"""Controlled examples for validating the Semgrep SQL rule."""
>>>>>>> f66a407 (Add controlled SQL examples for SAST verification)


def direct_sql_example(connection, title):
    return connection.execute(
<<<<<<< HEAD
        "SELECT id, title FROM products WHERE title = ?",
        (title,),
=======
        f"SELECT id, title FROM products WHERE title = '{title}'"
>>>>>>> f66a407 (Add controlled SQL examples for SAST verification)
    ).fetchall()


def assigned_sql_example(connection, title):
<<<<<<< HEAD
    query = "SELECT id, title FROM products WHERE title = ?"
    return connection.execute(query, (title,)).fetchall()
=======
    query = f"SELECT id, title FROM products WHERE title = '{title}'"
    return connection.execute(query).fetchall()
>>>>>>> f66a407 (Add controlled SQL examples for SAST verification)
