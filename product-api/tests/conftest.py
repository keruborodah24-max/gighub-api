
  # tests/conftest.py
import pytest
from fastapi.testclient import TestClient
from main import app

@pytest.fixture
def client():
    """Create a test client for the FastAPI app."""
    # Clear the mock databases before each test
    from main import users_db, products_db
    users_db.clear()
    products_db.clear()
    
    # Reset product ID counter
    import main
    main.product_id_counter = 1
    
    yield TestClient(app)

@pytest.fixture
def test_user():
    """Create a test user for authentication tests."""
    return {
        "username": "testuser",
        "email": "test@example.com",
        "password": "testpass123",
        "full_name": "Test User"
    }

@pytest.fixture
def auth_headers(client, test_user):
    """Get authentication headers for protected endpoints."""
    # Register user
    client.post("/register", json=test_user)
    
    # Login
    response = client.post(
        "/login",
        data={"username": test_user["username"], "password": test_user["password"]}
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}  
