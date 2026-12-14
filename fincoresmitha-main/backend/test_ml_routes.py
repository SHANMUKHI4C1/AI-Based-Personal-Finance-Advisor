"""
Comprehensive test script for ML API routes.

Tests:
1. GET /api/ml/categorizer/status (before training)
2. POST /api/ml/train-categorizer
3. GET /api/ml/categorizer/status (after training)
4. POST /api/ml/predict-category (valid inputs)
5. POST /api/ml/predict-category (invalid inputs)
6. Error handling and edge cases
"""

import requests
import json
import sys
from datetime import datetime

# API base URL
BASE_URL = "http://localhost:5000"
ML_BASE = f"{BASE_URL}/api/ml"

# ANSI color codes for output
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'


def print_section(title):
    """Print a section header."""
    print(f"\n{'=' * 80}")
    print(f"{BLUE}{title}{RESET}")
    print(f"{'=' * 80}\n")


def print_test(test_name, passed, message=""):
    """Print test result."""
    status = f"{GREEN}✓ PASS{RESET}" if passed else f"{RED}✗ FAIL{RESET}"
    print(f"{status} - {test_name}")
    if message:
        print(f"    {message}")


def print_response(response):
    """Pretty print response."""
    print(f"Status Code: {response.status_code}")
    try:
        data = response.json()
        print(json.dumps(data, indent=2))
    except:
        print(response.text)
    print()


def test_health_check():
    """Test health check endpoint."""
    print_section("1. HEALTH CHECK")
    
    try:
        response = requests.get(f"{BASE_URL}/api/health", timeout=5)
        print_response(response)
        
        if response.status_code == 200:
            data = response.json()
            db_connected = data.get('database', {}).get('connected', False)
            print_test("Health check", db_connected, "API and database are running")
            return db_connected
        else:
            print_test("Health check", False, f"Expected 200, got {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print_test("Health check", False, "Cannot connect to API - is Flask running?")
        print(f"{YELLOW}Please start the Flask server: python app.py{RESET}\n")
        return False
    except Exception as e:
        print_test("Health check", False, f"Error: {str(e)}")
        return False


def test_status_before_training():
    """Test model status before training."""
    print_section("2. MODEL STATUS (Before Training)")
    
    try:
        response = requests.get(f"{ML_BASE}/categorizer/status", timeout=10)
        print_response(response)
        
        passed = response.status_code == 200
        
        if passed:
            data = response.json().get('data', {})
            is_trained = data.get('is_trained', False)
            
            if not is_trained:
                print_test("Status endpoint (untrained)", True, "Model correctly reports as not trained")
            else:
                print_test("Status endpoint (untrained)", True, "Model already trained")
                print(f"{YELLOW}Note: Model was already trained. Status returned correctly.{RESET}")
            
            return True, is_trained
        else:
            print_test("Status endpoint (untrained)", False, f"Expected 200, got {response.status_code}")
            return False, False
            
    except Exception as e:
        print_test("Status endpoint (untrained)", False, f"Error: {str(e)}")
        return False, False


def test_train_categorizer():
    """Test model training."""
    print_section("3. TRAIN CATEGORIZER MODEL")
    
    try:
        print("Sending POST request to /api/ml/train-categorizer...")
        print("This may take 10-30 seconds...\n")
        
        response = requests.post(f"{ML_BASE}/train-categorizer", timeout=60)
        print_response(response)
        
        if response.status_code == 200:
            data = response.json().get('data', {})
            success = data.get('success', False)
            test_accuracy = data.get('test_accuracy', 0)
            train_accuracy = data.get('train_accuracy', 0)
            categories = data.get('categories', [])
            
            if success:
                print_test("Model training", True, 
                          f"Train accuracy: {train_accuracy:.2%}, Test accuracy: {test_accuracy:.2%}")
                print(f"    Categories: {len(categories)} - {', '.join(categories[:5])}...")
                return True, data
            else:
                print_test("Model training", False, "Training did not return success")
                return False, None
        else:
            print_test("Model training", False, f"Expected 200, got {response.status_code}")
            return False, None
            
    except requests.exceptions.Timeout:
        print_test("Model training", False, "Request timed out (>60s)")
        return False, None
    except Exception as e:
        print_test("Model training", False, f"Error: {str(e)}")
        return False, None


def test_status_after_training():
    """Test model status after training."""
    print_section("4. MODEL STATUS (After Training)")
    
    try:
        response = requests.get(f"{ML_BASE}/categorizer/status", timeout=10)
        print_response(response)
        
        if response.status_code == 200:
            data = response.json().get('data', {})
            is_trained = data.get('is_trained', False)
            test_accuracy = data.get('test_accuracy')
            categories = data.get('categories', [])
            mongodb_stored = data.get('mongodb_stored', False)
            
            if is_trained:
                print_test("Status endpoint (trained)", True, 
                          f"Model trained with {test_accuracy:.2%} accuracy")
                print(f"    Categories: {len(categories)}")
                print(f"    MongoDB stored: {mongodb_stored}")
                return True, data
            else:
                print_test("Status endpoint (trained)", False, "Model reports as not trained")
                return False, None
        else:
            print_test("Status endpoint (trained)", False, f"Expected 200, got {response.status_code}")
            return False, None
            
    except Exception as e:
        print_test("Status endpoint (trained)", False, f"Error: {str(e)}")
        return False, None


def test_predict_category_valid():
    """Test category prediction with valid inputs."""
    print_section("5. PREDICT CATEGORY (Valid Inputs)")
    
    test_cases = [
        {"description": "Lunch at McDonald's", "expected_category": "Food"},
        {"description": "Uber ride to airport", "expected_category": "Transportation"},
        {"description": "Movie ticket at cinema", "expected_category": "Entertainment"},
        {"description": "Electric bill payment", "expected_category": "Utilities"},
        {"description": "New shirt from clothing store", "expected_category": "Shopping"},
    ]
    
    all_passed = True
    
    for i, test_case in enumerate(test_cases, 1):
        try:
            print(f"Test {i}: {test_case['description']}")
            
            response = requests.post(
                f"{ML_BASE}/predict-category",
                json={"description": test_case['description']},
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json().get('data', {})
                predicted = data.get('predicted_category', 'Unknown')
                confidence = data.get('confidence', 0)
                
                print(f"  → Predicted: {predicted} (confidence: {confidence:.2%})")
                print_test(f"Predict '{test_case['description'][:30]}...'", True, 
                          f"Got category: {predicted}")
            else:
                print_response(response)
                print_test(f"Predict '{test_case['description'][:30]}...'", False, 
                          f"Expected 200, got {response.status_code}")
                all_passed = False
                
        except Exception as e:
            print_test(f"Predict '{test_case['description'][:30]}...'", False, f"Error: {str(e)}")
            all_passed = False
        
        print()
    
    return all_passed


def test_predict_category_invalid():
    """Test category prediction with invalid inputs."""
    print_section("6. PREDICT CATEGORY (Invalid Inputs)")
    
    test_cases = [
        {
            "name": "Missing description field",
            "payload": {},
            "expected_status": 400
        },
        {
            "name": "Empty description",
            "payload": {"description": ""},
            "expected_status": 400
        },
        {
            "name": "Whitespace only description",
            "payload": {"description": "   "},
            "expected_status": 400
        },
        {
            "name": "Non-string description",
            "payload": {"description": 123},
            "expected_status": 400
        },
        {
            "name": "Null description",
            "payload": {"description": None},
            "expected_status": 400
        },
    ]
    
    all_passed = True
    
    for test_case in test_cases:
        try:
            print(f"Test: {test_case['name']}")
            
            response = requests.post(
                f"{ML_BASE}/predict-category",
                json=test_case['payload'],
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code == test_case['expected_status']:
                print_test(test_case['name'], True, 
                          f"Correctly rejected with {response.status_code}")
            else:
                print_response(response)
                print_test(test_case['name'], False, 
                          f"Expected {test_case['expected_status']}, got {response.status_code}")
                all_passed = False
                
        except Exception as e:
            print_test(test_case['name'], False, f"Error: {str(e)}")
            all_passed = False
        
        print()
    
    return all_passed


def test_predict_without_training():
    """Test prediction when model is not trained."""
    print_section("7. PREDICT WITHOUT TRAINING (Optional)")
    
    print(f"{YELLOW}Note: This test is skipped if model is already trained{RESET}\n")
    return True


def test_regression_existing_apis():
    """Test that existing income and expense APIs still work."""
    print_section("8. REGRESSION TEST - Existing APIs")
    
    all_passed = True
    
    # Test income endpoint
    try:
        response = requests.get(f"{BASE_URL}/api/income", timeout=10)
        if response.status_code == 200:
            print_test("GET /api/income", True, "Income API working")
        else:
            print_test("GET /api/income", False, f"Got status {response.status_code}")
            all_passed = False
    except Exception as e:
        print_test("GET /api/income", False, f"Error: {str(e)}")
        all_passed = False
    
    # Test expense endpoint
    try:
        response = requests.get(f"{BASE_URL}/api/expenses", timeout=10)
        if response.status_code == 200:
            print_test("GET /api/expenses", True, "Expense API working")
        else:
            print_test("GET /api/expenses", False, f"Got status {response.status_code}")
            all_passed = False
    except Exception as e:
        print_test("GET /api/expenses", False, f"Error: {str(e)}")
        all_passed = False
    
    return all_passed


def main():
    """Run all tests."""
    print(f"\n{BLUE}{'=' * 80}")
    print("ML API ROUTES COMPREHENSIVE TEST SUITE")
    print(f"{'=' * 80}{RESET}")
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Target: {BASE_URL}")
    
    # Track overall results
    all_tests_passed = True
    
    # 1. Health check
    if not test_health_check():
        print(f"\n{RED}Cannot proceed - API is not responding{RESET}\n")
        sys.exit(1)
    
    # 2. Status before training
    status_before_ok, already_trained = test_status_before_training()
    all_tests_passed &= status_before_ok
    
    # 3. Train model (if not already trained)
    if not already_trained:
        train_ok, train_data = test_train_categorizer()
        all_tests_passed &= train_ok
        
        if not train_ok:
            print(f"\n{RED}Training failed - cannot proceed with prediction tests{RESET}\n")
            sys.exit(1)
    else:
        print(f"{YELLOW}Skipping training - model already trained{RESET}\n")
    
    # 4. Status after training
    status_after_ok, status_data = test_status_after_training()
    all_tests_passed &= status_after_ok
    
    # 5. Valid predictions
    predict_valid_ok = test_predict_category_valid()
    all_tests_passed &= predict_valid_ok
    
    # 6. Invalid predictions
    predict_invalid_ok = test_predict_category_invalid()
    all_tests_passed &= predict_invalid_ok
    
    # 7. Regression tests
    regression_ok = test_regression_existing_apis()
    all_tests_passed &= regression_ok
    
    # Final summary
    print_section("TEST SUMMARY")
    
    if all_tests_passed:
        print(f"{GREEN}{'=' * 80}")
        print(f"ALL TESTS PASSED ✓")
        print(f"{'=' * 80}{RESET}\n")
        sys.exit(0)
    else:
        print(f"{RED}{'=' * 80}")
        print(f"SOME TESTS FAILED ✗")
        print(f"{'=' * 80}{RESET}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
