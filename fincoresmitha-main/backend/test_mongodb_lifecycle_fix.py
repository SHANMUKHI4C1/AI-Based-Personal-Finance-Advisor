"""
Test MongoDB client lifecycle fix.
Verifies that multiple consecutive requests work without connection errors.
"""

import sys
import os
import requests
import json
import time

print('=' * 70)
print('MONGODB LIFECYCLE FIX - VERIFICATION TEST')
print('=' * 70)
print()

BASE_URL = 'http://localhost:5000'

# Check if server is running
print("Step 1: Checking if Flask backend is running...")
try:
    response = requests.get(f'{BASE_URL}/api/health', timeout=5)
    print(f"✅ Backend is running at {BASE_URL}")
    print()
except requests.exceptions.ConnectionError:
    print(f"❌ Backend server not running at {BASE_URL}")
    print("   Please start the server:")
    print("   cd fincoresmitha-main/backend")
    print("   .\\venv\\Scripts\\Activate.ps1")
    print("   python app.py")
    print()
    sys.exit(1)

# Test sequence to verify connection stays open between requests
print("Step 2: Testing multiple consecutive API requests...")
print("(This would fail before the fix with 'Cannot use MongoClient after close')")
print('-' * 70)

test_results = []

# Test 1: First request - GET /api/analytics/status
print("\nTest 1: GET /api/analytics/status (1st request)")
try:
    response = requests.get(f'{BASE_URL}/api/analytics/status', timeout=10)
    success = response.status_code == 200
    test_results.append(('GET /api/analytics/status (1st)', response.status_code, success))
    print(f"  Status: {response.status_code} {'✅' if success else '❌'}")
    if success:
        data = response.json()
        print(f"  Model trained: {data.get('data', {}).get('is_trained')}")
except Exception as e:
    test_results.append(('GET /api/analytics/status (1st)', 'ERROR', False))
    print(f"  ❌ ERROR: {str(e)}")

# Test 2: Second request - GET /api/analytics/trends
print("\nTest 2: GET /api/analytics/trends (2nd request)")
print("  (Would fail with 'MongoClient after close' before fix)")
try:
    response = requests.get(f'{BASE_URL}/api/analytics/trends', timeout=10)
    success = response.status_code == 200
    test_results.append(('GET /api/analytics/trends', response.status_code, success))
    print(f"  Status: {response.status_code} {'✅' if success else '❌'}")
    if success:
        data = response.json()
        print(f"  Total months: {data.get('total_months')}")
        print(f"  Data sufficiency: {data.get('data_sufficiency', {}).get('status')}")
        if data.get('monthly_data'):
            first_month = data['monthly_data'][0]
            print(f"  First month: {first_month['month']} - ₹{first_month['total_amount']:,.2f}")
    else:
        error_data = response.json()
        print(f"  ❌ Error: {error_data.get('message')}")
except Exception as e:
    test_results.append(('GET /api/analytics/trends', 'ERROR', False))
    print(f"  ❌ ERROR: {str(e)}")

# Test 3: Third request - GET /api/analytics/status again
print("\nTest 3: GET /api/analytics/status (3rd request)")
print("  (Verifying connection still works)")
try:
    response = requests.get(f'{BASE_URL}/api/analytics/status', timeout=10)
    success = response.status_code == 200
    test_results.append(('GET /api/analytics/status (2nd)', response.status_code, success))
    print(f"  Status: {response.status_code} {'✅' if success else '❌'}")
except Exception as e:
    test_results.append(('GET /api/analytics/status (2nd)', 'ERROR', False))
    print(f"  ❌ ERROR: {str(e)}")

# Test 4: Fourth request - POST /api/analytics/train
print("\nTest 4: POST /api/analytics/train (4th request - Critical test)")
print("  (This was failing with 'Cannot use MongoClient after close')")
try:
    response = requests.post(f'{BASE_URL}/api/analytics/train', timeout=30)
    success = response.status_code == 200
    test_results.append(('POST /api/analytics/train', response.status_code, success))
    print(f"  Status: {response.status_code} {'✅' if success else '❌'}")
    if success:
        data = response.json()
        print(f"  Training months: {data.get('training_months')}")
        print(f"  Testing months: {data.get('testing_months')}")
        if data.get('metrics'):
            metrics = data['metrics']
            print(f"  Test R²: {metrics.get('test_r2', 'N/A'):.4f}")
            print(f"  Test MAE: ₹{metrics.get('test_mae', 0):,.2f}")
    else:
        error_data = response.json()
        print(f"  ❌ Error: {error_data.get('message')}")
        if 'MongoClient after close' in error_data.get('message', ''):
            print("  🔴 CONNECTION LIFECYCLE ISSUE STILL PRESENT!")
except Exception as e:
    test_results.append(('POST /api/analytics/train', 'ERROR', False))
    print(f"  ❌ ERROR: {str(e)}")

# Test 5: Fifth request - GET /api/analytics/metrics
print("\nTest 5: GET /api/analytics/metrics (5th request)")
try:
    response = requests.get(f'{BASE_URL}/api/analytics/metrics', timeout=10)
    success = response.status_code == 200
    test_results.append(('GET /api/analytics/metrics', response.status_code, success))
    print(f"  Status: {response.status_code} {'✅' if success else '❌'}")
    if success:
        data = response.json()
        print(f"  Metrics available: {data.get('available')}")
except Exception as e:
    test_results.append(('GET /api/analytics/metrics', 'ERROR', False))
    print(f"  ❌ ERROR: {str(e)}")

# Test 6: Sixth request - GET /api/analytics/predict
print("\nTest 6: GET /api/analytics/predict?months_ahead=1 (6th request)")
try:
    response = requests.get(f'{BASE_URL}/api/analytics/predict?months_ahead=1', timeout=10)
    success = response.status_code == 200
    test_results.append(('GET /api/analytics/predict', response.status_code, success))
    print(f"  Status: {response.status_code} {'✅' if success else '❌'}")
    if success:
        data = response.json()
        print(f"  Forecast horizon: {data.get('months_ahead')} month(s)")
        if data.get('predictions'):
            pred = data['predictions'][0]
            print(f"  Prediction: {pred['month']} - ₹{pred['predicted_amount']:,.2f}")
    else:
        error_data = response.json()
        print(f"  ❌ Error: {error_data.get('message')}")
except Exception as e:
    test_results.append(('GET /api/analytics/predict', 'ERROR', False))
    print(f"  ❌ ERROR: {str(e)}")

# Test 7: Test other endpoints to ensure no regression
print("\nTest 7: GET /api/expenses (7th request - Regression test)")
try:
    response = requests.get(f'{BASE_URL}/api/expenses', timeout=10)
    success = response.status_code == 200
    test_results.append(('GET /api/expenses', response.status_code, success))
    print(f"  Status: {response.status_code} {'✅' if success else '❌'}")
    if success:
        data = response.json()
        print(f"  Expense count: {data.get('count')}")
except Exception as e:
    test_results.append(('GET /api/expenses', 'ERROR', False))
    print(f"  ❌ ERROR: {str(e)}")

# Summary
print()
print('=' * 70)
print('TEST SUMMARY')
print('=' * 70)
print()

passed = sum(1 for _, _, success in test_results if success)
total = len(test_results)

print(f"Results: {passed}/{total} tests passed")
print()

for endpoint, status, success in test_results:
    status_str = str(status) if isinstance(status, int) else status
    result = '✅ PASS' if success else '❌ FAIL'
    print(f"  {result}  {endpoint:40s} HTTP {status_str}")

print()

if passed == total:
    print("╔════════════════════════════════════════════════════════════════╗")
    print("║                                                                ║")
    print("║               ✅ ALL TESTS PASSED - FIX VERIFIED               ║")
    print("║                                                                ║")
    print("║   MongoDB connection stays open between requests               ║")
    print("║   Multiple consecutive API calls work correctly                ║")
    print("║   Analytics endpoints functional                               ║")
    print("║                                                                ║")
    print("╚════════════════════════════════════════════════════════════════╝")
    sys.exit(0)
else:
    print("╔════════════════════════════════════════════════════════════════╗")
    print("║                                                                ║")
    print("║                  ⚠️  SOME TESTS FAILED                         ║")
    print("║                                                                ║")
    print("║   Check the error messages above for details                  ║")
    print("║                                                                ║")
    print("╚════════════════════════════════════════════════════════════════╝")
    sys.exit(1)
