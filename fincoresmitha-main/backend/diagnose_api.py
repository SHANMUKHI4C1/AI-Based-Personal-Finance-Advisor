"""
Step 4: Test API endpoints directly
"""

import sys
import os
import requests
import json

print('=' * 70)
print('STEP 4: API ENDPOINTS DIAGNOSIS')
print('=' * 70)
print()

BASE_URL = 'http://localhost:5000'

print(f"Testing against: {BASE_URL}")
print("NOTE: Ensure Flask backend is running (python app.py)")
print()

# Test 1: GET /api/analytics/trends
print('1. TEST: GET /api/analytics/trends')
print('-' * 70)

try:
    response = requests.get(f'{BASE_URL}/api/analytics/trends', timeout=10)
    print(f"Status Code: {response.status_code}")
    print(f"Response Headers: {dict(response.headers)}")
    print()
    print("Response Body:")
    print(json.dumps(response.json(), indent=2))
    print()
except requests.exceptions.ConnectionError:
    print("❌ Connection Error: Backend server not running!")
    print("   Start the server with: python app.py")
    print()
except Exception as e:
    print(f"❌ Error: {str(e)}")
    print()

# Test 2: GET /api/analytics/status
print('2. TEST: GET /api/analytics/status')
print('-' * 70)

try:
    response = requests.get(f'{BASE_URL}/api/analytics/status', timeout=10)
    print(f"Status Code: {response.status_code}")
    print()
    print("Response Body:")
    print(json.dumps(response.json(), indent=2))
    print()
except requests.exceptions.ConnectionError:
    print("❌ Connection Error: Backend server not running!")
    print()
except Exception as e:
    print(f"❌ Error: {str(e)}")
    print()

# Test 3: POST /api/analytics/train
print('3. TEST: POST /api/analytics/train')
print('-' * 70)

try:
    response = requests.post(f'{BASE_URL}/api/analytics/train', timeout=30)
    print(f"Status Code: {response.status_code}")
    print()
    print("Response Body:")
    print(json.dumps(response.json(), indent=2))
    print()
except requests.exceptions.ConnectionError:
    print("❌ Connection Error: Backend server not running!")
    print()
except Exception as e:
    print(f"❌ Error: {str(e)}")
    print()

print('=' * 70)
print('STEP 4 COMPLETE')
print('=' * 70)
print()
print("If you see connection errors, start the backend:")
print("  python app.py")
