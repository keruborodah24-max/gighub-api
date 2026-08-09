import requests

login_data = {'username': 'admin', 'password': 'admin123'}
login_resp = requests.post('http://localhost:8000/login', data=login_data)
token = login_resp.json()['access_token']
headers = {'Authorization': f'Bearer {token}'}

# Search for 'Nairobi'
response = requests.get('http://localhost:8000/documents/search', params={'q': 'Nairobi'}, headers=headers)
data = response.json()
print(f'Found {data["total"]} documents containing "Nairobi"')
for doc in data['results']:
    print(f'  - {doc["original_filename"]} (City: {doc["city"]})')

# Search for 'Mombasa'
response = requests.get('http://localhost:8000/documents/search', params={'q': 'Mombasa'}, headers=headers)
data = response.json()
print(f'\nFound {data["total"]} documents containing "Mombasa"')
for doc in data['results']:
    print(f'  - {doc["original_filename"]} (City: {doc["city"]})')

# Search for 'jpg' (should find all)
response = requests.get('http://localhost:8000/documents/search', params={'q': 'jpg'}, headers=headers)
data = response.json()
print(f'\nFound {data["total"]} documents containing "jpg"')
for doc in data['results']:
    print(f'  - {doc["original_filename"]} (City: {doc["city"]})')
