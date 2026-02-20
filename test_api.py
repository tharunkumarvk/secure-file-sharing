"""
Test script to verify the API endpoints
"""
import requests
import json
from pathlib import Path

# API base URL (change for deployed version)
BASE_URL = "http://localhost:8000"


def test_health():
    """Test health check endpoint"""
    print("Testing health check...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    print()


def test_upload_text():
    """Test text upload"""
    print("Testing text upload...")
    
    data = {
        "text": "This is a secret message!",
        "max_downloads": 3,
        "expiry_hours": 1
    }
    
    response = requests.post(f"{BASE_URL}/upload", data=data)
    print(f"Status: {response.status_code}")
    result = response.json()
    print(f"Response: {json.dumps(result, indent=2)}")
    
    if response.status_code == 200:
        access_code = result['access_code']
        print(f"\n✓ Access code: {access_code}")
        return access_code
    print()
    return None


def test_upload_file():
    """Test file upload"""
    print("Testing file upload...")
    
    # Create a test file
    test_content = b"This is test file content for secure sharing!"
    
    files = {
        'file': ('test.txt', test_content, 'text/plain')
    }
    
    data = {
        'max_downloads': 5,
        'expiry_hours': 24
    }
    
    response = requests.post(f"{BASE_URL}/upload", files=files, data=data)
    print(f"Status: {response.status_code}")
    result = response.json()
    print(f"Response: {json.dumps(result, indent=2)}")
    
    if response.status_code == 200:
        access_code = result['access_code']
        print(f"\n✓ Access code: {access_code}")
        return access_code
    print()
    return None


def test_download_text(access_code):
    """Test text download"""
    print(f"Testing text download with code: {access_code}...")
    
    response = requests.get(f"{BASE_URL}/download/{access_code}")
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"Response: {json.dumps(result, indent=2)}")
        print(f"\n✓ Decrypted text: {result['text']}")
    else:
        print(f"Error: {response.text}")
    print()


def test_download_file(access_code):
    """Test file download"""
    print(f"Testing file download with code: {access_code}...")
    
    response = requests.get(f"{BASE_URL}/download/{access_code}")
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        content = response.content
        print(f"✓ Downloaded {len(content)} bytes")
        print(f"Content: {content.decode('utf-8')}")
        print(f"Remaining downloads: {response.headers.get('X-Remaining-Downloads')}")
    else:
        print(f"Error: {response.text}")
    print()


def run_tests():
    """Run all tests"""
    print("=" * 60)
    print("API Test Suite")
    print("=" * 60)
    print()
    
    # Test health
    test_health()
    
    # Test text upload and download
    text_code = test_upload_text()
    if text_code:
        test_download_text(text_code)
    
    # Test file upload and download
    file_code = test_upload_file()
    if file_code:
        test_download_file(file_code)
    
    print("=" * 60)
    print("Tests completed!")
    print("=" * 60)


if __name__ == "__main__":
    try:
        run_tests()
    except requests.exceptions.ConnectionError:
        print("✗ Error: Could not connect to the API")
        print("Make sure the server is running: uvicorn app.main:app --reload")
    except Exception as e:
        print(f"✗ Error: {e}")
