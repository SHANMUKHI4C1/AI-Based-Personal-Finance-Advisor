"""
API Test Suite for Phase 4.2: Analytics Service Layer and API Integration

Tests all analytics API endpoints:
- GET /api/analytics/status
- POST /api/analytics/train
- GET /api/analytics/predict
- GET /api/analytics/metrics
- GET /api/analytics/trends

Run: python test_phase4_2_api.py
(Requires Flask server running on http://localhost:5000)
"""

import sys
import os
import requests
import json
import time
from datetime import datetime

# API base URL
BASE_URL = "http://localhost:5000/api"
ANALYTICS_URL = f"{BASE_URL}/analytics"


def print_header(title):
    """Print formatted header."""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def print_subheader(title):
    """Print formatted subheader."""
    print(f"\n--- {title} ---")


def print_response(response):
    """Print formatted API response."""
    print(f"Status Code: {response.status_code}")
    try:
        data = response.json()
        print(f"Response: {json.dumps(data, indent=2)}")
    except:
        print(f"Response (text): {response.text}")


def test_health_check():
    """Test 0: Health check endpoint."""
    print_header("TEST 0: HEALTH CHECK")
    
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        print_response(response)
        
        if response.status_code == 200:
            data = response.json()
            if data.get('status') == 'healthy':
                print("\n✅ TEST 0 PASSED: Backend is running and healthy")
                return True
        
        print("\n❌ TEST 0 FAILED: Backend not healthy")
        return False
        
    except requests.exceptions.ConnectionError:
        print("\n❌ TEST 0 FAILED: Cannot connect to backend")
        print("   Make sure Flask server is running on http://localhost:5000")
        return False
    except Exception as e:
        print(f"\n❌ TEST 0 FAILED: {str(e)}")
        return False


def test_status_before_training():
    """Test 1: Get status before training."""
    print_header("TEST 1: GET /api/analytics/status (before training)")
    
    try:
        response = requests.get(f"{ANALYTICS_URL}/status", timeout=5)
        print_response(response)
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        
        assert 'data' in data, "Response missing 'data' field"
        assert data['data']['is_trained'] == False, "Model should not be trained initially"
        
        print("\n✅ TEST 1 PASSED: Status endpoint working, model not trained")
        return True
        
    except AssertionError as e:
        print(f"\n❌ TEST 1 FAILED: {str(e)}")
        return False
    except Exception as e:
        print(f"\n❌ TEST 1 FAILED: {str(e)}")
        return False


def test_predict_without_training():
    """Test 2: Try to predict without training first."""
    print_header("TEST 2: GET /api/analytics/predict (without training)")
    
    try:
        response = requests.get(f"{ANALYTICS_URL}/predict?months_ahead=1", timeout=5)
        print_response(response)
        
        assert response.status_code == 404, f"Expected 404, got {response.status_code}"
        data = response.json()
        
        assert 'error' in data, "Response missing 'error' field"
        assert 'Not Found' in data['error'], "Expected 'Not Found' error"
        
        print("\n✅ TEST 2 PASSED: Correctly returns 404 when model not trained")
        return True
        
    except AssertionError as e:
        print(f"\n❌ TEST 2 FAILED: {str(e)}")
        return False
    except Exception as e:
        print(f"\n❌ TEST 2 FAILED: {str(e)}")
        return False


def test_train_model():
    """Test 3: Train the prediction model."""
    print_header("TEST 3: POST /api/analytics/train")
    
    print_subheader("Note: This test requires at least 3 months of expense data in MongoDB")
    print("If insufficient data, the test will show proper error handling")
    
    try:
        response = requests.post(f"{ANALYTICS_URL}/train", json={}, timeout=30)
        print_response(response)
        
        if response.status_code == 400:
            # Insufficient data - this is acceptable
            data = response.json()
            assert 'error' in data, "Response missing 'error' field"
            print("\n⚠️  TEST 3: Insufficient data (expected if no expenses in MongoDB)")
            print("   This is correct behavior - model requires at least 3 months of data")
            return 'insufficient'
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        
        assert 'data' in data, "Response missing 'data' field"
        assert data['data']['success'] == True, "Training should succeed"
        assert 'metrics' in data['data'], "Response missing 'metrics'"
        
        print("\n✅ TEST 3 PASSED: Model trained successfully")
        return True
        
    except AssertionError as e:
        print(f"\n❌ TEST 3 FAILED: {str(e)}")
        return False
    except Exception as e:
        print(f"\n❌ TEST 3 FAILED: {str(e)}")
        return False


def test_status_after_training(training_result):
    """Test 4: Get status after training."""
    print_header("TEST 4: GET /api/analytics/status (after training)")
    
    if training_result == 'insufficient':
        print("⚠️  Skipping: Model not trained due to insufficient data")
        return 'skipped'
    
    try:
        response = requests.get(f"{ANALYTICS_URL}/status", timeout=5)
        print_response(response)
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        
        assert 'data' in data, "Response missing 'data' field"
        
        if training_result == True:
            assert data['data']['is_trained'] == True, "Model should be trained"
            assert 'metrics' in data['data'], "Status should include metrics"
        
        print("\n✅ TEST 4 PASSED: Status reflects training state correctly")
        return True
        
    except AssertionError as e:
        print(f"\n❌ TEST 4 FAILED: {str(e)}")
        return False
    except Exception as e:
        print(f"\n❌ TEST 4 FAILED: {str(e)}")
        return False


def test_predict_valid_horizon(training_result):
    """Test 5: Predict with valid horizon."""
    print_header("TEST 5: GET /api/analytics/predict (valid horizon)")
    
    if training_result != True:
        print("⚠️  Skipping: Model not trained")
        return 'skipped'
    
    try:
        # Test 1 month
        print_subheader("5.1: Predict next 1 month")
        response = requests.get(f"{ANALYTICS_URL}/predict?months_ahead=1", timeout=5)
        print_response(response)
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        
        assert 'data' in data, "Response missing 'data' field"
        assert data['data']['success'] == True, "Prediction should succeed"
        assert len(data['data']['predictions']) == 1, "Should have 1 prediction"
        
        # Test 3 months
        print_subheader("5.2: Predict next 3 months")
        response = requests.get(f"{ANALYTICS_URL}/predict?months_ahead=3", timeout=5)
        data = response.json()
        
        assert len(data['data']['predictions']) == 3, "Should have 3 predictions"
        
        # Verify prediction structure
        pred = data['data']['predictions'][0]
        assert 'predicted_amount' in pred, "Missing predicted_amount"
        assert 'lower_bound' in pred, "Missing lower_bound"
        assert 'upper_bound' in pred, "Missing upper_bound"
        assert pred['predicted_amount'] >= 0, "Prediction should be non-negative"
        
        print("\n✅ TEST 5 PASSED: Predictions generated successfully")
        return True
        
    except AssertionError as e:
        print(f"\n❌ TEST 5 FAILED: {str(e)}")
        return False
    except Exception as e:
        print(f"\n❌ TEST 5 FAILED: {str(e)}")
        return False


def test_predict_invalid_horizon(training_result):
    """Test 6: Predict with invalid horizon."""
    print_header("TEST 6: GET /api/analytics/predict (invalid horizons)")
    
    if training_result != True:
        print("⚠️  Skipping: Model not trained")
        return 'skipped'
    
    try:
        # Test negative horizon
        print_subheader("6.1: Negative horizon")
        response = requests.get(f"{ANALYTICS_URL}/predict?months_ahead=-1", timeout=5)
        print_response(response)
        
        assert response.status_code == 400, f"Expected 400, got {response.status_code}"
        
        # Test horizon > 12
        print_subheader("6.2: Horizon > 12")
        response = requests.get(f"{ANALYTICS_URL}/predict?months_ahead=15", timeout=5)
        print_response(response)
        
        assert response.status_code == 400, f"Expected 400, got {response.status_code}"
        
        # Test zero horizon
        print_subheader("6.3: Zero horizon")
        response = requests.get(f"{ANALYTICS_URL}/predict?months_ahead=0", timeout=5)
        print_response(response)
        
        assert response.status_code == 400, f"Expected 400, got {response.status_code}"
        
        print("\n✅ TEST 6 PASSED: Invalid horizons rejected correctly")
        return True
        
    except AssertionError as e:
        print(f"\n❌ TEST 6 FAILED: {str(e)}")
        return False
    except Exception as e:
        print(f"\n❌ TEST 6 FAILED: {str(e)}")
        return False


def test_get_metrics(training_result):
    """Test 7: Get model metrics."""
    print_header("TEST 7: GET /api/analytics/metrics")
    
    try:
        response = requests.get(f"{ANALYTICS_URL}/metrics", timeout=5)
        print_response(response)
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        
        assert 'data' in data, "Response missing 'data' field"
        
        if training_result == True:
            assert data['data']['available'] == True, "Metrics should be available"
            assert 'metrics' in data['data'], "Response missing metrics"
            metrics = data['data']['metrics']
            assert 'test_mae' in metrics, "Missing test_mae"
            assert 'test_r2' in metrics, "Missing test_r2"
        else:
            assert data['data']['available'] == False, "Metrics should not be available"
        
        print("\n✅ TEST 7 PASSED: Metrics endpoint working correctly")
        return True
        
    except AssertionError as e:
        print(f"\n❌ TEST 7 FAILED: {str(e)}")
        return False
    except Exception as e:
        print(f"\n❌ TEST 7 FAILED: {str(e)}")
        return False


def test_get_trends():
    """Test 8: Get spending trends."""
    print_header("TEST 8: GET /api/analytics/trends")
    
    try:
        response = requests.get(f"{ANALYTICS_URL}/trends", timeout=5)
        print_response(response)
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        
        assert 'data' in data, "Response missing 'data' field"
        assert 'monthly_data' in data['data'], "Response missing monthly_data"
        assert 'summary' in data['data'], "Response missing summary"
        
        # If data exists, verify structure
        if data['data']['total_months'] > 0:
            monthly = data['data']['monthly_data'][0]
            assert 'month' in monthly, "Missing month field"
            assert 'total_amount' in monthly, "Missing total_amount field"
        
        print("\n✅ TEST 8 PASSED: Trends endpoint working correctly")
        return True
        
    except AssertionError as e:
        print(f"\n❌ TEST 8 FAILED: {str(e)}")
        return False
    except Exception as e:
        print(f"\n❌ TEST 8 FAILED: {str(e)}")
        return False


def run_all_tests():
    """Run complete API test suite."""
    print("\n" + "=" * 70)
    print("  PHASE 4.2 API TEST SUITE")
    print("  Analytics Service Layer and API Integration")
    print("=" * 70)
    print(f"  Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  API: {BASE_URL}")
    print("=" * 70)
    
    results = {}
    
    # Test 0: Health check (must pass)
    results['test_0'] = test_health_check()
    if not results['test_0']:
        print("\n" + "=" * 70)
        print("  ⚠️  BACKEND NOT RUNNING - TESTS ABORTED")
        print("=" * 70)
        return False
    
    # Test 1-8: Analytics endpoints
    results['test_1'] = test_status_before_training()
    results['test_2'] = test_predict_without_training()
    training_result = test_train_model()
    results['test_3'] = training_result if training_result in [True, False] else False
    results['test_4'] = test_status_after_training(training_result)
    results['test_5'] = test_predict_valid_horizon(training_result)
    results['test_6'] = test_predict_invalid_horizon(training_result)
    results['test_7'] = test_get_metrics(training_result)
    results['test_8'] = test_get_trends()
    
    # Summary
    print_header("TEST SUMMARY")
    
    # Count results
    total_tests = len([k for k in results.keys() if k != 'test_0'])
    passed_tests = sum(1 for k, v in results.items() if k != 'test_0' and v == True)
    failed_tests = sum(1 for k, v in results.items() if k != 'test_0' and v == False)
    skipped_tests = sum(1 for k, v in results.items() if k != 'test_0' and v == 'skipped')
    
    print(f"\nTotal Tests: {total_tests}")
    print(f"Passed: {passed_tests} ✅")
    print(f"Failed: {failed_tests} ❌")
    print(f"Skipped: {skipped_tests} ⚠️")
    if passed_tests + skipped_tests > 0:
        print(f"Success Rate: {(passed_tests/(total_tests-skipped_tests)*100):.1f}% (excluding skipped)")
    
    print("\nDetailed Results:")
    test_names = {
        'test_0': 'Health Check',
        'test_1': 'Status (before training)',
        'test_2': 'Predict without training',
        'test_3': 'Train model',
        'test_4': 'Status (after training)',
        'test_5': 'Predict (valid horizon)',
        'test_6': 'Predict (invalid horizon)',
        'test_7': 'Get metrics',
        'test_8': 'Get trends'
    }
    
    for i, (test_key, name) in enumerate(test_names.items()):
        if test_key in results:
            result = results[test_key]
            if result == True:
                status = "✅ PASS"
            elif result == False:
                status = "❌ FAIL"
            elif result == 'skipped':
                status = "⚠️  SKIP"
            elif result == 'insufficient':
                status = "⚠️  INSUF"
            else:
                status = "❓ UNKNOWN"
            print(f"  Test {i}: {name:<30} {status}")
    
    if training_result == 'insufficient':
        print("\n" + "=" * 70)
        print("  ⚠️  NOTE: Some tests skipped due to insufficient MongoDB data")
        print("  To test training/prediction, add at least 3 months of expenses")
        print("  Other endpoints tested successfully")
        print("=" * 70)
    elif failed_tests == 0:
        print("\n" + "=" * 70)
        print("  🎉 ALL TESTS PASSED! Phase 4.2 API integration complete.")
        print("=" * 70)
        return True
    else:
        print("\n" + "=" * 70)
        print(f"  ⚠️  {failed_tests} TEST(S) FAILED. Review errors above.")
        print("=" * 70)
        return False


if __name__ == '__main__':
    print("\nSTARTING API TEST SUITE")
    print("Make sure Flask backend is running on http://localhost:5000")
    print("Waiting 2 seconds...")
    time.sleep(2)
    
    success = run_all_tests()
    sys.exit(0 if success else 1)
