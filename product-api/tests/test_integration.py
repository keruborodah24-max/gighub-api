# tests/test_integration.py
import pytest

def test_full_crud_flow(client):
    """Test the full CRUD flow from registration to deletion."""
    
    # 1. Create a user
    user_data = {
        "username": "integration_user",
        "email": "integration@example.com",
        "password": "testpass123",
        "full_name": "Integration User"
    }
    register_response = client.post("/register", json=user_data)
    assert register_response.status_code == 201
    
    # 2. Log in with that user
    login_response = client.post(
        "/login",
        data={"username": user_data["username"], "password": user_data["password"]}
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    # 3. Create a product
    product_data = {
        "name": "Integration Test Product",
        "description": "This is an integration test product",
        "price": 49.99,
        "stock": 5
    }
    create_response = client.post("/products", json=product_data, headers=headers)
    assert create_response.status_code == 201
    product_id = create_response.json()["id"]
    
    # 4. Get the product
    get_response = client.get(f"/products/{product_id}", headers=headers)
    assert get_response.status_code == 200
    assert get_response.json()["name"] == product_data["name"]
    
    # 5. Update the product
    update_data = {
        "name": "Updated Integration Product",
        "price": 59.99
    }
    update_response = client.patch(f"/products/{product_id}", json=update_data, headers=headers)
    assert update_response.status_code == 200
    assert update_response.json()["name"] == update_data["name"]
    assert update_response.json()["price"] == update_data["price"]
    
    # 6. List products to verify
    list_response = client.get("/products", headers=headers)
    assert list_response.status_code == 200
    products = list_response.json()
    assert len(products) >= 1
    assert any(p["id"] == product_id for p in products)
    
    # 7. Delete the product
    delete_response = client.delete(f"/products/{product_id}", headers=headers)
    assert delete_response.status_code == 204
    
    # 8. Verify deletion
    verify_response = client.get(f"/products/{product_id}", headers=headers)
    assert verify_response.status_code == 404