import requests

login_data = {'username': 'admin', 'password': 'admin123'}
login_resp = requests.post('http://localhost:8000/login', data=login_data)
token = login_resp.json()['access_token']
headers = {'Authorization': f'Bearer {token}'}

print("=" * 50)
print("KEYWORD SEARCH TESTS")
print("=" * 50)

# Search for 'Nairobi'
response = requests.get('http://localhost:8000/documents/search', params={'q': 'Nairobi'}, headers=headers)
data = response.json()
print(f'\n1. Search for "Nairobi":')
print(f'   Found {data["total"]} documents')
for doc in data['results']:
    print(f'   - {doc["original_filename"]} (City: {doc["city"]})')

# Search for 'Mombasa'
response = requests.get('http://localhost:8000/documents/search', params={'q': 'Mombasa'}, headers=headers)
data = response.json()
print(f'\n2. Search for "Mombasa":')
print(f'   Found {data["total"]} documents')
for doc in data['results']:
    print(f'   - {doc["original_filename"]} (City: {doc["city"]})')

# Search for 'jpg' (should find all)
response = requests.get('http://localhost:8000/documents/search', params={'q': 'jpg'}, headers=headers)
data = response.json()
print(f'\n3. Search for "jpg":')
print(f'   Found {data["total"]} documents')
for doc in data['results']:
    print(f'   - {doc["original_filename"]} (City: {doc["city"]})')

# Search for something that doesn't exist
response = requests.get('http://localhost:8000/documents/search', params={'q': 'nonexistent'}, headers=headers)
data = response.json()
print(f'\n4. Search for "nonexistent":')
print(f'   Found {data["total"]} documents')

print("\n" + "=" * 50)
print("SEARCH TESTS COMPLETE!")
print("=" * 50)
