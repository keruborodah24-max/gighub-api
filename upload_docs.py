import requests
from PIL import Image, ImageDraw
import io
import os

# Create test images
def create_test_image(text, filename):
    img = Image.new('RGB', (200, 100), color='#4CAF50')
    d = ImageDraw.Draw(img)
    d.text((20, 40), text, fill='white')
    img.save(filename, 'JPEG')
    print(f'Created {filename}')

# Create 3 test images
print("Creating test images...")
create_test_image('Nairobi', 'nairobi.jpg')
create_test_image('Mombasa', 'mombasa.jpg')
create_test_image('Kisumu', 'kisumu.jpg')

# Login
print("Logging in...")
login_data = {'username': 'admin', 'password': 'admin123'}
login_resp = requests.post('http://localhost:8000/login', data=login_data)
token = login_resp.json()['access_token']
headers = {'Authorization': f'Bearer {token}'}
print('Logged in successfully!')

# Upload Nairobi
print("\nUploading Nairobi...")
with open('nairobi.jpg', 'rb') as f:
    files = {'file': ('nairobi.jpg', f, 'image/jpeg')}
    data = {'city': 'Nairobi', 'country': 'Kenya', 'description': 'Test document from Nairobi'}
    response = requests.post('http://localhost:8000/documents/upload', files=files, data=data, headers=headers)
    if response.status_code == 201:
        result = response.json()
        print(f'Uploaded Nairobi: ID {result["document_id"]}')
    else:
        print(f'Failed Nairobi: {response.text}')

# Upload Mombasa
print("\nUploading Mombasa...")
with open('mombasa.jpg', 'rb') as f:
    files = {'file': ('mombasa.jpg', f, 'image/jpeg')}
    data = {'city': 'Mombasa', 'country': 'Kenya', 'description': 'Test document from Mombasa'}
    response = requests.post('http://localhost:8000/documents/upload', files=files, data=data, headers=headers)
    if response.status_code == 201:
        result = response.json()
        print(f'Uploaded Mombasa: ID {result["document_id"]}')
    else:
        print(f'Failed Mombasa: {response.text}')

# Upload Kisumu
print("\nUploading Kisumu...")
with open('kisumu.jpg', 'rb') as f:
    files = {'file': ('kisumu.jpg', f, 'image/jpeg')}
    data = {'city': 'Kisumu', 'country': 'Kenya', 'description': 'Test document from Kisumu'}
    response = requests.post('http://localhost:8000/documents/upload', files=files, data=data, headers=headers)
    if response.status_code == 201:
        result = response.json()
        print(f'Uploaded Kisumu: ID {result["document_id"]}')
    else:
        print(f'Failed Kisumu: {response.text}')

print('\nAll uploads complete!')
