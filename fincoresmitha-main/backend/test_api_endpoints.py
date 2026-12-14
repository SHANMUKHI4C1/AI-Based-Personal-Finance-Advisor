"""
Comprehensive API endpoint testing after JSON serialization fix.
Tests all analytics endpoints with detailed reporting.
"""

import sys
import os
import requests
import json
import time

print('=' * 70)
print('API ENDPOINT TESTING - POST JSON SERIALIZATION FIX')
print('=' * 70)
print()

BASE_URL = 'http://localhost:5000'

# Check if server is running
print("Checking if Flask backend is running...")
try:
    response = requests.get(f'{BASE_URL}/api/analytics/status', timeout=5)
    print(f"✅ Backend is running at {BASE_URL}")
    print()
except requests.exceptions.ConnectionError:
    print(f"❌ Backend server not running at {BASE_URL}")
    print("   Please start the server with: python app.py")
    print()
    sys.exit(1)

# Test 1: GET /api/analytics/status
print('TEST 1: GET /api/analytics/status')
print('-' * 70)
try:
    response = requests.get(f'{BASE_URL}/api/analytics/status', timeout=10)
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        print("✅ SUCCESS")
        data = response.json()
        print(f"Model Trained: {data.get('data', {}).get('is_trained')}")
        print(f"Status: {data.get('data', {}).get('status')}")
    else:
        print("❌ FAILED")
        print(f"Response: {response.text}")
    print()
except Exception as e:
    print(f"❌ ERROR: {str(e)}")
    print()

# Test 2: GET /api/analytics/trends
print('TEST 2: GET /api/analytics/trends')
print('-' * 70)
try:
    response = requests.get(f'{BASE_URL}/api/analytics/trends', timeout=10)
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        print("✅ SUCCESS - JSON serialization working!")
        data = response.json()
        print(f"Success: {data.get('success')}")
        print(f"Total Months: {data.get('total_months')}")
        print(f"Monthly Data Count: {len(data.get('monthly_data', []))}")
        
        if data.get('monthly_data'):
            print("First 3 months:")
            for month_data in data['monthly_data'][:3]:
                print(f"  - {month_data['month']}: ₹{month_data['total_amount']:,.2f} ({month_data['transaction_count']} transactions)")
        
        print(f"Data Sufficiency: {data.get('data_sufficiency', {}).get('status')}")
    else:
        print("❌ FAILED")
        print(f"Error: {response.json().get('error')}")
        print(f"Message: {response.json().get('message')}")
    print()
except Exception as e:
    print(f"❌ ERROR: {str(e)}")
    print()

# Test 3: POST /api/analytics/train
print('TEST 3: POST /api/analytics/train')
print('-' * 70)
try:
    print("Training prediction model...")
    response = requests.post(f'{BASE_URL}/api/analytics/train', timeout=30)
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        print("✅ SUCCESS - Model trained successfully!")
        data = response.json()
        print(f"Training Months: {data.get('training_months')}")
        print(f"Testing Months: {data.get('testing_months')}")
        
        if data.get('metrics'):
            metrics = data['metrics']
            print(f"Model Metrics:")
            print(f"  - Test R²: {metrics.get('test_r2', 'N/A'):.4f}")
            print(f"  - Test MAE: ₹{metrics.get('test_mae', 0):,.2f}")
            print(f"  - Test RMSE: ₹{metrics.get('test_rmse', 0):,.2f}")
            print(f"  - Quality: {metrics.get('quality', 'N/A')}")
        
        print(f"Model Equation: {data.get('model_equation', 'N/A')}")
    else:
        print("❌ FAILED")
        print(f"Error: {response.json().get('error')}")
        print(f"Message: {response.json().get('message')}")
    print()
except Exception as e:
    print(f"❌ ERROR: {str(e)}")
    print()

# Test 4: GET /api/analytics/metrics
print('TEST 4: GET /api/analytics/metrics')
print('-' * 70)
try:
    response = requests.get(f'{BASE_URL}/api/analytics/metrics', timeout=10)
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        print("✅ SUCCESS")
        data = response.json()
        print(f"Metrics Available: {data.get('available')}")
        
        if data.get('metrics'):
            metrics = data['metrics']
            print(f"Model Performance:")
            print(f"  - Train R²: {metrics.get('train_r2', 'N/A')}")
            print(f"  - Test R²: {metrics.get('test_r2', 'N/A')}")
            print(f"  - Train MAE: ₹{metrics.get('train_mae', 0):,.2f}")
            print(f"  - Test MAE: ₹{metrics.get('test_mae', 0):,.2f}")
    else:
        print("❌ FAILED")
        print(f"Response: {response.text}")
    print()
except Exception as e:
    print(f"❌ ERROR: {str(e)}")
    print()

# Test 5: GET /api/analytics/predict?months_ahead=1
print('TEST 5: GET /api/analytics/predict?months_ahead=1')
print('-' * 70)
try:
    response = requests.get(f'{BASE_URL}/api/analytics/predict?months_ahead=1', timeout=10)
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        print("✅ SUCCESS - Predictions generated!")
        data = response.json()
        print(f"Forecast Horizon: {data.get('months_ahead')} month(s)")
        
        if data.get('predictions'):
            print(f"Predictions:")
            for pred in data['predictions']:
                print(f"  - {pred['month']}: ₹{pred['predicted_amount']:,.2f} (±₹{pred.get('margin_of_error', 0):,.2f})")
        
        print(f"Confidence Level: {data.get('confidence_level', 'N/A')}")
    else:
        print("❌ FAILED")
        print(f"Error: {response.json().get('error')}")
        print(f"Message: {response.json().get('message')}")
    print()
except Exception as e:
    print(f"❌ ERROR: {str(e)}")
    print()

# Test 6: GET /api/analytics/predict?months_ahead=3
print('TEST 6: GET /api/analytics/predict?months_ahead=3')
print('-' * 70)
try:
    response = requests.get(f'{BASE_URL}/api/analytics/predict?months_ahead=3', timeout=10)
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        print("✅ SUCCESS")
        data = response.json()
        print(f"Forecast Horizon: {data.get('months_ahead')} month(s)")
        
        if data.get('predictions'):
            print(f"Predictions:")
            for pred in data['predictions']:
                print(f"  - {pred['month']}: ₹{pred['predicted_amount']:,.2f}")
    else:
        print("❌ FAILED")
        print(f"Error: {response.json().get('error')}")
        print(f"Message: {response.json().get('message')}")
    print()
except Exception as e:
    print(f"❌ ERROR: {str(e)}")
    print()

# Summary
print('=' * 70)
print('API TESTING COMPLETE')
print('=' * 70)
print()
print("Summary:")
print("  1. Model status check: Run test to see result")
print("  2. Spending trends retrieval: Run test to see result")
print("  3. Model training: Run test to see result")
print("  4. Model metrics retrieval: Run test to see result")
print("  5. 1-month prediction: Run test to see result")
print("  6. 3-month prediction: Run test to see result")
print()
print("If all tests passed:")
print("  ✅ JSON serialization fix is working")
print("  ✅ Analytics APIs are functional")
print("  ✅ Frontend dashboard should now work")
print()
