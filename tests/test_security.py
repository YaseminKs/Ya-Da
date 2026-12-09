from app.security import hash_password, verify_password


def test_password_is_not_stored_as_plain_text():
    password = "TestPassword123"
    hashed_password = hash_password(password)

    assert hashed_password != password
    assert password not in hashed_password


def test_password_uses_argon2id():
    hashed_password = hash_password("TestPassword123")

    assert hashed_password.startswith("$argon2id$")


def test_correct_password_verification():
    password = "TestPassword123"
    hashed_password = hash_password(password)

    assert verify_password(password, hashed_password) is True


def test_wrong_password_verification():
    hashed_password = hash_password("TestPassword123")

    assert verify_password("WrongPassword123", hashed_password) is False


def test_same_password_generates_different_hashes():
    password = "TestPassword123"

    first_hash = hash_password(password)
    second_hash = hash_password(password)

    assert first_hash != second_hash
    assert verify_password(password, first_hash) is True
    assert verify_password(password, second_hash) is True