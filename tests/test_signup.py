import pytest
from app import app
from database import init_db, get_db_connection


@pytest.fixture
def client(tmp_path, monkeypatch):
    # Create a separate temporary database for testing
    test_db = tmp_path / "test_users.db"
    monkeypatch.setenv("DATABASE_PATH", str(test_db))

    app.config["TESTING"] = True
    app.config["SECRET_KEY"] = "test-secret-key"

    init_db()

    with app.test_client() as client:
        yield client


# Test 1: Successful Registration
def test_signup_success(client):
    response = client.post("/signup", data={
        "fullname": "Test User",
        "email": "test1@example.com",
        "password": "password123",
        "confirm_password": "password123"
    }, follow_redirects=True)

    assert b"Registration successful!" in response.data


# Test 2: Duplicate Email
def test_duplicate_email(client):
    data = {
        "fullname": "Test User",
        "email": "duplicate@example.com",
        "password": "password123",
        "confirm_password": "password123"
    }

    client.post("/signup", data=data)

    response = client.post(
        "/signup",
        data=data,
        follow_redirects=True
    )

    assert b"Email already registered!" in response.data


# Test 3: Invalid Email
def test_invalid_email(client):
    response = client.post("/signup", data={
        "fullname": "Test User",
        "email": "invalidemail",
        "password": "password123",
        "confirm_password": "password123"
    }, follow_redirects=True)

    assert b"Invalid email address!" in response.data


# Test 4: Password Mismatch
def test_password_mismatch(client):
    response = client.post("/signup", data={
        "fullname": "Test User",
        "email": "test2@example.com",
        "password": "password123",
        "confirm_password": "different123"
    }, follow_redirects=True)

    assert b"Passwords do not match!" in response.data


# Test 5: Weak Password
def test_weak_password(client):
    response = client.post("/signup", data={
        "fullname": "Test User",
        "email": "test3@example.com",
        "password": "123",
        "confirm_password": "123"
    }, follow_redirects=True)

    assert b"Password must contain at least 8 characters!" in response.data