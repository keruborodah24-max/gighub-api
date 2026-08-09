"""
Test script for webhook registration and notification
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

# Login as admin (using form data)
print("🔐 Logging in as admin...")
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

# Register a webhook
print("\n🔗 Registering webhook...")
try:
    webhook_data = {
        "webhook_url": "https://webhook.site/your-test-url",
        "event_type": "document.enriched"
    }
    response = requests.post(
        f"{BASE_URL}/webhooks/register",
        params=webhook_data,
        headers=headers,
        timeout=5
    )
    print(f"   Status: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"   ✅ Webhook ID: {result.get('webhook', {}).get('id')}")
        print(f"   ✅ Message: {result.get('message')}")
    else:
        print(f"   ❌ Failed: {response.text}")
except Exception as e:
    print(f"   ❌ Error: {e}")

# List all webhooks
print("\n📋 Listing all webhooks...")
try:
    response = requests.get(
        f"{BASE_URL}/webhooks",
        headers=headers,
        timeout=5
    )
    if response.status_code == 200:
        webhooks = response.json()
        print(f"   ✅ Webhooks registered: {len(webhooks)}")
        for w in webhooks:
            print(f"      - ID: {w.get('id')}, Event: {w.get('event_type')}")
    else:
        print(f"   ❌ Failed: {response.status_code} - {response.text}")
except Exception as e:
    print(f"   ❌ Error: {e}")

# Upload a document to trigger notification
print("\n📤 Uploading document to trigger webhook...")
try:
    files = {'file': ('webhook_test.txt', 'Test for webhook'.encode())}
    data = {'city': 'Nairobi', 'country': 'Kenya', 'description': 'Webhook test'}
    response = requests.post(
        f"{BASE_URL}/documents/upload",
        files=files,
        data=data,
        headers=headers,
        timeout=10
    )
    print(f"   Status: {response.status_code}")
    if response.status_code == 201:
        result = response.json()
        print(f"   ✅ Document ID: {result.get('document_id')}")
        print(f"   ✅ Status: {result.get('status')}")
        print(f"   ✅ Message: {result.get('message')}")
    else:
        print(f"   ❌ Failed: {response.text}")
except Exception as e:
    print(f"   ❌ Error: {e}")

print("\n✅ Webhook test complete!")
