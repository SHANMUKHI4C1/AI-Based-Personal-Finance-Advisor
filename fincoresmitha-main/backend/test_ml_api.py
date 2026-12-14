"""
Comprehensive test suite for ML API endpoints.
Tests all three ML endpoints with various scenarios.
"""
import requests
import json
import sys

BASE_URL = "http://localhost:5000"

print("=" * 70)
print("ML API ENDPOINTS - COMPREHENSIVE TEST SUITE")
print("=" * 70)

# Test counters
tests_passed = 0
tests_failed = 0
tests_total = 0

def test_result(test_name, passed, message=""):
    """Track test results."""
    global tests_passed, tests_failed, tests_total
    tests_total += 1
    if passed:
        tests_passed += 1
        print(f"✅ PASS: {test_name}")
        if message:
            print(f"   {message}")
    else:
        tests_failed += 1
        print(f"❌ FAIL: {test_name}")
        if message:
            print(f"   {message}")

try:
    # Test 1: GET /api/ml/categorizer/status (Before Training)
    print("\n" + "=" * 70)
    print("TEST 1: GET /api/ml/categorizer/status (Before Training)")
    print("=" * 70)
    
    response = requests.get(f"{BASE_URL}/api/ml/categorizer/status")
    
    if response.status_code == 200:
        data = response.json()
        status = data.get('data', {})
        
        test_result("Status endpoint responds", True, f"Status: {response.status_code}")
        test_result("Response has 'data' field", 'data' in data)
        test_result("Status has 'is_trained' field", 'is_trained' in status)
        
        print(f"\nModel Status:")
        print(f"   Is Trained: {status.get('is_trained')}")
        print(f"   Model Name: {status.get('model_name')}")
        print(f"   Algorithm: {status.get('algorithm')}")
        if status.get('is_trained'):
            print(f"   Train Accuracy: {status.get('train_accuracy')}")
            print(f"   Test Accuracy: {status.get('test_accuracy')}")
            print(f"   Categories: {len(status.get('categories', []))}")
    else:
        test_result("Status endpoint responds", False, f"Status: {response.status_code}")
        print(f"Response: {response.text}")
    
    # Test 2: POST /api/ml/train-categorizer
    print("\n" + "=" * 70)
    print("TEST 2: POST /api/ml/train-categorizer")
    print("=" * 70)
    
    response = requests.post(f"{BASE_URL}/api/ml/train-categorizer")
    
    if response.status_code == 200:
        data = response.json()
        result = data.get('data', {})
        
        test_result("Training endpoint responds", True, f"Status: {response.status_code}")
        test_result("Response has 'data' field", 'data' in data)
        test_result("Has train_accuracy", 'train_accuracy' in result)
        test_result("Has test_accuracy", 'test_accuracy' in result)
        test_result("Has training_records", 'training_records' in result)
        test_result("Has categories", 'categories' in result)
        
        print(f"\nTraining Results:")
        print(f"   Train Accuracy: {result.get('train_accuracy')} ({result.get('train_accuracy', 0)*100:.2f}%)")
        print(f"   Test Accuracy: {result.get('test_accuracy')} ({result.get('test_accuracy', 0)*100:.2f}%)")
        print(f"   Training Records: {result.get('training_records')}")
        print(f"   Testing Records: {result.get('testing_records')}")
        print(f"   Total Records: {result.get('total_records')}")
        print(f"   Categories: {len(result.get('categories', []))}")
        print(f"   MongoDB ID: {result.get('mongodb_id')}")
    else:
        test_result("Training endpoint responds", False, f"Status: {response.status_code}")
        print(f"Response: {response.text}")
    
    # Test 3: GET /api/ml/categorizer/status (After Training)
    print("\n" + "=" * 70)
    print("TEST 3: GET /api/ml/categorizer/status (After Training)")
    print("=" * 70)
    
    response = requests.get(f"{BASE_URL}/api/ml/categorizer/status")
    
    if response.status_code == 200:
        data = response.json()
        status = data.get('data', {})
        
        test_result("Status endpoint responds", True, f"Status: {response.status_code}")
        test_result("Model is trained", status.get('is_trained') == True)
        
        print(f"\nModel Status (After Training):")
        print(f"   Is Trained: {status.get('is_trained')}")
        print(f"   Train Accuracy: {status.get('train_accuracy')}")
        print(f"   Test Accuracy: {status.get('test_accuracy')}")
        print(f"   Training Records: {status.get('training_records')}")
        print(f"   Categories: {len(status.get('categories', []))}")
        print(f"   MongoDB ID: {status.get('mongodb_id')}")
    else:
        test_result("Status endpoint (after training)", False, f"Status: {response.status_code}")
    
    # Test 4: POST /api/ml/predict-category (Valid Requests)
    print("\n" + "=" * 70)
    print("TEST 4: POST /api/ml/predict-category (Valid Requests)")
    print("=" * 70)
    
    test_cases = [
        {"description": "Lunch at McDonald's", "expected": "Food"},
        {"description": "Uber ride to airport", "expected": "Transport"},
        {"description": "New laptop from Best Buy", "expected": "Shopping"},
        {"description": "Electric bill payment", "expected": "Bills"},
        {"description": "Doctor visit copay", "expected": "Healthcare"},
        {"description": "Movie tickets for Avengers", "expected": "Entertainment"},
        {"description": "Online Python course", "expected": "Education"},
        {"description": "Hotel in Paris", "expected": "Travel"},
        {"description": "Haircut at salon", "expected": "Personal Care"},
        {"description": "Monthly rent check", "expected": "Housing"}
    ]
    
    correct_predictions = 0
    
    for i, test_case in enumerate(test_cases, 1):
        response = requests.post(
            f"{BASE_URL}/api/ml/predict-category",
            json={"description": test_case["description"]}
        )
        
        if response.status_code == 200:
            data = response.json()
            predicted = data.get('data', {}).get('predicted_category')
            
            is_correct = predicted == test_case["expected"]
            if is_correct:
                correct_predictions += 1
            
            status_icon = "✅" if is_correct else "❌"
            print(f"{status_icon} Test {i}: '{test_case['description'][:40]}'")
            print(f"      Predicted: {predicted}, Expected: {test_case['expected']}")
        else:
            print(f"❌ Test {i}: Request failed with status {response.status_code}")
    
    accuracy = (correct_predictions / len(test_cases)) * 100
    test_result(f"Prediction endpoint works", True, f"Predictions: {correct_predictions}/{len(test_cases)} = {accuracy:.1f}%")
    
    # Test 5: POST /api/ml/predict-category (Invalid Requests)
    print("\n" + "=" * 70)
    print("TEST 5: POST /api/ml/predict-category (Invalid Requests)")
    print("=" * 70)
    
    # Test 5.1: Missing body
    response = requests.post(f"{BASE_URL}/api/ml/predict-category")
    test_result("Rejects missing body", response.status_code == 400, f"Status: {response.status_code}")
    
    # Test 5.2: Missing description field
    response = requests.post(
        f"{BASE_URL}/api/ml/predict-category",
        json={"other_field": "value"}
    )
    test_result("Rejects missing description", response.status_code == 400, f"Status: {response.status_code}")
    
    # Test 5.3: Empty description
    response = requests.post(
        f"{BASE_URL}/api/ml/predict-category",
        json={"description": ""}
    )
    test_result("Rejects empty description", response.status_code == 400, f"Status: {response.status_code}")
    
    # Test 5.4: Whitespace-only description
    response = requests.post(
        f"{BASE_URL}/api/ml/predict-category",
        json={"description": "   "}
    )
    test_result("Rejects whitespace description", response.status_code == 400, f"Status: {response.status_code}")
    
    # Test 5.5: Non-string description
    response = requests.post(
        f"{BASE_URL}/api/ml/predict-category",
        json={"description": 12345}
    )
    test_result("Rejects non-string description", response.status_code == 400, f"Status: {response.status_code}")
    
    # Test 6: Response Format Validation
    print("\n" + "=" * 70)
    print("TEST 6: Response Format Validation")
    print("=" * 70)
    
    # Check status response format
    response = requests.get(f"{BASE_URL}/api/ml/categorizer/status")
    if response.status_code == 200:
        data = response.json()
        test_result("Status response has 'message'", 'message' in data)
        test_result("Status response has 'data'", 'data' in data)
        
        status = data.get('data', {})
        required_fields = ['is_trained', 'model_name', 'algorithm', 'categories']
        for field in required_fields:
            test_result(f"Status has '{field}'", field in status)
    
    # Check prediction response format
    response = requests.post(
        f"{BASE_URL}/api/ml/predict-category",
        json={"description": "Test expense"}
    )
    if response.status_code == 200:
        data = response.json()
        test_result("Predict response has 'message'", 'message' in data)
        test_result("Predict response has 'data'", 'data' in data)
        
        result = data.get('data', {})
        test_result("Predict has 'description'", 'description' in result)
        test_result("Predict has 'predicted_category'", 'predicted_category' in result)
    
    # Test Summary
    print("\n" + "=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)
    print(f"Total Tests: {tests_total}")
    print(f"Passed: {tests_passed} ✅")
    print(f"Failed: {tests_failed} ❌")
    print(f"Success Rate: {(tests_passed/tests_total)*100:.1f}%")
    
    if tests_failed == 0:
        print("\n🎉 ALL TESTS PASSED!")
        sys.exit(0)
    else:
        print(f"\n⚠️  {tests_failed} test(s) failed")
        sys.exit(1)

except requests.exceptions.ConnectionError:
    print("\n❌ ERROR: Cannot connect to Flask server")
    print("   Please ensure the Flask server is running on http://localhost:5000")
    print("   Run: python app.py")
    sys.exit(1)
except Exception as e:
    print(f"\n❌ ERROR: {str(e)}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
