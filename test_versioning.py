"""
Test script for document versioning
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

# Login (using form data)
print("🔐 Logging in...")
try:
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    login_response = requests.post(
        f"{BASE_URL}/login",
        data=login_data,  # Form data
        timeout=5
    )
    
    if login_response.status_code != 200:
        print(f"❌ Login failed with status {login_response.status_code}")
        print(f"Response: {login_response.text}")
        sys.exit(1)
    
    data = login_response.json()
    token = data.get("access_token")
    if not token:
        print("❌ No token found in response")
        sys.exit(1)
    
    headers = {"Authorization": f"Bearer {token}"}
    print("✅ Login successful!")
    
except requests.exceptions.ConnectionError:
    print("❌ Cannot connect to server. Make sure the server is running:")
    print("   python -m uvicorn main:app --reload")
    sys.exit(1)
except Exception as e:
    print(f"❌ Login failed: {e}")
    sys.exit(1)

# Upload first version
print("\n📤 Uploading version 1...")
try:
    files = {'file': ('test_v1.txt', 'Content version 1'.encode())}
    data = {'city': 'Nairobi', 'country': 'Kenya', 'description': 'Version 1'}
    response = requests.post(
        f"{BASE_URL}/documents/upload-versioned",
        files=files,
        data=data,
        headers=headers,
        timeout=10
    )
    if response.status_code == 201:
        result = response.json()
        print(f"   ✅ Document ID: {result.get('document_id')}")
        print(f"   ✅ Version: {result.get('version')}")
        print(f"   ✅ Status: {result.get('status')}")
    else:
        print(f"   ❌ Upload failed: {response.status_code} - {response.text}")
except Exception as e:
    print(f"   ❌ Error: {e}")

# Upload second version
print("\n📤 Uploading version 2...")
try:
    files = {'file': ('test_v2.txt', 'Content version 2 - Updated'.encode())}
    data = {'city': 'Nairobi', 'country': 'Kenya', 'description': 'Version 2'}
    response = requests.post(
        f"{BASE_URL}/documents/upload-versioned",
        files=files,
        data=data,
        headers=headers,
        timeout=10
    )
    if response.status_code == 201:
        result = response.json()
        print(f"   ✅ Document ID: {result.get('document_id')}")
        print(f"   ✅ Version: {result.get('version')}")
        print(f"   ✅ Status: {result.get('status')}")
    else:
        print(f"   ❌ Upload failed: {response.status_code} - {response.text}")
except Exception as e:
    print(f"   ❌ Error: {e}")

print("\n✅ Versioning test complete!")
