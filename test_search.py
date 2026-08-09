"""
Test script for document search
"""
import requests
import sys

# Check if requests is installed
try:
    import requests
except ImportError:
    print("❌ requests module not found. Install it with: pip install requests")
    sys.exit(1)

BASE_URL = "http://localhost:8000"

# Login to get token (using form data)
print("🔐 Logging in...")
try:
    # Use form data instead of JSON
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    login_response = requests.post(
        f"{BASE_URL}/login",
        data=login_data,  # Changed from json= to data=
        timeout=5
    )
    
    print(f"Status Code: {login_response.status_code}")
    
    # Check if login was successful
    if login_response.status_code != 200:
        print(f"❌ Login failed with status {login_response.status_code}")
        print(f"Response: {login_response.text}")
        sys.exit(1)
    
    data = login_response.json()
    token = data.get("access_token")
    
    if not token:
        print("❌ No token found in response")
        print(f"Response: {data}")
        sys.exit(1)
    
    headers = {"Authorization": f"Bearer {token}"}
    print("✅ Login successful!")
    print(f"Token: {token[:50]}...")
    
except requests.exceptions.ConnectionError:
    print("❌ Cannot connect to server. Make sure the server is running:")
    print("   python -m uvicorn main:app --reload")
    sys.exit(1)
except Exception as e:
    print(f"❌ Login failed: {e}")
    sys.exit(1)

# Test search with different filters
print("\n🔍 Testing search endpoint:\n")

# 1. Search by city
print("1. Search by city (Nairobi):")
try:
    response = requests.get(
        f"{BASE_URL}/documents/search",
        params={"city": "Nairobi"},
        headers=headers,
        timeout=5
    )
    if response.status_code == 200:
        data = response.json()
        print(f"   ✅ Found {data.get('total', 0)} documents")
        if data.get('total', 0) > 0:
            for doc in data.get('results', [])[:3]:
                print(f"      - {doc.get('original_filename')} ({doc.get('city')})")
    else:
        print(f"   ❌ Error: {response.status_code} - {response.text}")
except Exception as e:
    print(f"   ❌ Error: {e}")

# 2. Search by status
print("\n2. Search by status (enriched):")
try:
    response = requests.get(
        f"{BASE_URL}/documents/search",
        params={"status": "enriched"},
        headers=headers,
        timeout=5
    )
    if response.status_code == 200:
        data = response.json()
        print(f"   ✅ Found {data.get('total', 0)} documents")
    else:
        print(f"   ❌ Error: {response.status_code} - {response.text}")
except Exception as e:
    print(f"   ❌ Error: {e}")

# 3. Search by keyword
print("\n3. Search by keyword (test):")
try:
    response = requests.get(
        f"{BASE_URL}/documents/search",
        params={"q": "test"},
        headers=headers,
        timeout=5
    )
    if response.status_code == 200:
        data = response.json()
        print(f"   ✅ Found {data.get('total', 0)} documents")
    else:
        print(f"   ❌ Error: {response.status_code} - {response.text}")
except Exception as e:
    print(f"   ❌ Error: {e}")

# 4. Search with multiple filters
print("\n4. Search with multiple filters (city=Nairobi, status=enriched):")
try:
    response = requests.get(
        f"{BASE_URL}/documents/search",
        params={"city": "Nairobi", "status": "enriched"},
        headers=headers,
        timeout=5
    )
    if response.status_code == 200:
        data = response.json()
        print(f"   ✅ Found {data.get('total', 0)} documents")
    else:
        print(f"   ❌ Error: {response.status_code} - {response.text}")
except Exception as e:
    print(f"   ❌ Error: {e}")

print("\n✅ Search test complete!")
