"""
Phase 3, Step 6: Complete End-to-End Verification Script
Tests all components of the ML expense categorization system
"""

import requests
import json
import time
from datetime import datetime
from pymongo import MongoClient

BASE_URL = "http://localhost:5000/api"

# ANSI color codes
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
CYAN = '\033[96m'
RESET = '\033[0m'

test_results = {
    'passed': 0,
    'failed': 0,
    'tests': []
}

def log_section(title):
    print(f"\n{'=' * 80}")
    print(f"{BLUE}{title}{RESET}")
    print(f"{'=' * 80}\n")

def log_test(test_name, passed, details=''):
    status = f"{GREEN}✓ PASS{RESET}" if passed else f"{RED}✗ FAIL{RESET}"
    print(f"{status} - {test_name}")
    if details:
        print(f"    {details}")
    
    test_results['tests'].append({
        'name': test_name,
        'passed': passed,
        'details': details
    })
    
    if passed:
        test_results['passed'] += 1
    else:
        test_results['failed'] += 1

def log_info(message):
    print(f"{CYAN}ℹ {message}{RESET}")

# =============================================================================
# TEST 1: MODEL TRAINING
# =============================================================================

def test_model_training():
    log_section("TEST 1: MODEL TRAINING")
    
    log_info("Triggering model training via API...")
    
    try:
        start_time = time.time()
        response = requests.post(f"{BASE_URL}/ml/train-categorizer", timeout=120)
        duration = time.time() - start_time
        
        if response.status_code == 200:
            data = response.json().get('data', {})
            
            # Verify training completed
            log_test(
                "Training API Response",
                data.get('success', False),
                f"Status: {response.status_code}, Duration: {duration:.2f}s"
            )
            
            # Verify evaluation metrics returned
            has_train_acc = 'train_accuracy' in data
            has_test_acc = 'test_accuracy' in data
            log_test(
                "Evaluation Metrics Returned",
                has_train_acc and has_test_acc,
                f"Train Acc: {data.get('train_accuracy', 'N/A')}, Test Acc: {data.get('test_accuracy', 'N/A')}"
            )
            
            # Verify categories returned
            categories = data.get('categories', [])
            log_test(
                "Categories Returned",
                len(categories) > 0,
                f"Found {len(categories)} categories"
            )
            
            # Verify dataset info
            has_training_records = 'training_records' in data
            has_testing_records = 'testing_records' in data
            log_test(
                "Dataset Info Returned",
                has_training_records and has_testing_records,
                f"Train: {data.get('training_records', 0)}, Test: {data.get('testing_records', 0)}"
            )
            
            # Verify algorithm info
            has_algorithm = 'algorithm' in data
            log_test(
                "Algorithm Info Returned",
                has_algorithm,
                f"Algorithm: {data.get('algorithm', 'N/A')}"
            )
            
            return data
        else:
            log_test("Training API Response", False, f"Status: {response.status_code}")
            return None
            
    except Exception as e:
        log_test("Training API Response", False, f"Error: {str(e)}")
        return None

# =============================================================================
# TEST 2: CATEGORY PREDICTION
# =============================================================================

def test_category_prediction():
    log_section("TEST 2: CATEGORY PREDICTION")
    
    # Test cases - 10 new expense descriptions
    test_cases = [
        "Coffee at Starbucks",
        "Taxi to office",
        "Netflix monthly subscription",
        "Gym membership fee",
        "Groceries from Walmart",
        "Electricity bill for November",
        "Doctor appointment consultation",
        "New laptop purchase",
        "Flight tickets to Paris",
        "College tuition payment"
    ]
    
    log_info(f"Testing {len(test_cases)} expense descriptions...")
    
    predictions = []
    
    for i, description in enumerate(test_cases, 1):
        try:
            response = requests.post(
                f"{BASE_URL}/ml/predict-category",
                json={"description": description},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json().get('data', {})
                predicted_category = data.get('predicted_category', 'N/A')
                confidence = data.get('confidence', 0)
                
                log_test(
                    f"Prediction {i}: '{description[:30]}...'",
                    True,
                    f"→ {predicted_category} ({confidence*100:.2f}%)"
                )
                
                predictions.append({
                    'description': description,
                    'category': predicted_category,
                    'confidence': confidence
                })
            else:
                log_test(
                    f"Prediction {i}: '{description[:30]}...'",
                    False,
                    f"Status: {response.status_code}"
                )
                
        except Exception as e:
            log_test(
                f"Prediction {i}: '{description[:30]}...'",
                False,
                f"Error: {str(e)}"
            )
    
    # Test invalid inputs
    log_info("\nTesting invalid inputs...")
    
    invalid_cases = [
        ({"description": ""}, "Empty description"),
        ({"description": "   "}, "Whitespace only"),
        ({}, "Missing description field"),
    ]
    
    for payload, test_name in invalid_cases:
        try:
            response = requests.post(
                f"{BASE_URL}/ml/predict-category",
                json=payload,
                timeout=10
            )
            
            log_test(
                f"Invalid Input: {test_name}",
                response.status_code == 400,
                f"Status: {response.status_code} (expected 400)"
            )
            
        except Exception as e:
            log_test(f"Invalid Input: {test_name}", False, f"Error: {str(e)}")
    
    return predictions

# =============================================================================
# TEST 3: MODEL STATUS
# =============================================================================

def test_model_status():
    log_section("TEST 3: MODEL STATUS")
    
    try:
        response = requests.get(f"{BASE_URL}/ml/categorizer/status", timeout=10)
        
        if response.status_code == 200:
            data = response.json().get('data', {})
            
            # Verify model is trained
            is_trained = data.get('is_trained', False)
            log_test("Model Trained Status", is_trained, f"Trained: {is_trained}")
            
            # Verify algorithm
            algorithm = data.get('algorithm', '')
            log_test(
                "Algorithm Info",
                len(algorithm) > 0,
                f"Algorithm: {algorithm}"
            )
            
            # Verify training date
            trained_at = data.get('trained_at', '')
            log_test(
                "Training Date",
                len(trained_at) > 0,
                f"Trained At: {trained_at}"
            )
            
            # Verify dataset size
            has_training = 'training_records' in data
            has_testing = 'testing_records' in data
            log_test(
                "Dataset Size Info",
                has_training and has_testing,
                f"Train: {data.get('training_records', 0)}, Test: {data.get('testing_records', 0)}"
            )
            
            # Verify accuracy metrics
            has_train_acc = 'train_accuracy' in data
            has_test_acc = 'test_accuracy' in data
            log_test(
                "Accuracy Metrics",
                has_train_acc and has_test_acc,
                f"Train: {data.get('train_accuracy', 0)*100:.2f}%, Test: {data.get('test_accuracy', 0)*100:.2f}%"
            )
            
            # Verify categories
            categories = data.get('categories', [])
            log_test(
                "Categories List",
                len(categories) > 0,
                f"Found {len(categories)} categories: {', '.join(categories[:5])}..."
            )
            
            return data
        else:
            log_test("Model Status API", False, f"Status: {response.status_code}")
            return None
            
    except Exception as e:
        log_test("Model Status API", False, f"Error: {str(e)}")
        return None

# =============================================================================
# TEST 4: MODEL PERSISTENCE (After Restart)
# =============================================================================

def test_model_persistence():
    log_section("TEST 4: MODEL PERSISTENCE")
    
    log_info("Note: Testing if previously saved model loads after server restart")
    log_info("Server restart will be simulated by checking model files exist")
    
    # Check if model files exist
    import os
    
    model_dir = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        'ml', 'models'
    )
    
    model_file = os.path.join(model_dir, 'expense_categorizer.pkl')
    vectorizer_file = os.path.join(model_dir, 'expense_vectorizer.pkl')
    metadata_file = os.path.join(model_dir, 'model_metadata.json')
    
    log_test(
        "Model File Exists",
        os.path.exists(model_file),
        f"Path: {model_file}"
    )
    
    log_test(
        "Vectorizer File Exists",
        os.path.exists(vectorizer_file),
        f"Path: {vectorizer_file}"
    )
    
    log_test(
        "Metadata File Exists",
        os.path.exists(metadata_file),
        f"Path: {metadata_file}"
    )
    
    # Test prediction after checking persistence
    log_info("Testing prediction with persisted model...")
    
    try:
        response = requests.post(
            f"{BASE_URL}/ml/predict-category",
            json={"description": "Dinner at restaurant"},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json().get('data', {})
            predicted = data.get('predicted_category', 'N/A')
            log_test(
                "Prediction After Persistence Check",
                True,
                f"Predicted: {predicted}"
            )
        else:
            log_test(
                "Prediction After Persistence Check",
                False,
                f"Status: {response.status_code}"
            )
            
    except Exception as e:
        log_test("Prediction After Persistence Check", False, f"Error: {str(e)}")

# =============================================================================
# TEST 5: MONGODB VERIFICATION
# =============================================================================

def test_mongodb():
    log_section("TEST 5: MONGODB VERIFICATION")
    
    try:
        client = MongoClient('mongodb://localhost:27017/', serverSelectionTimeoutMS=5000)
        db = client['finance_advisor']
        collection = db['ml_models']
        
        # Check connection
        client.server_info()
        log_test("MongoDB Connection", True, "Connected successfully")
        
        # Find expense_categorizer metadata
        model_doc = collection.find_one({'model_name': 'expense_categorizer'})
        
        if model_doc:
            log_test(
                "Model Metadata Exists",
                True,
                f"Document ID: {model_doc.get('_id')}"
            )
            
            # Verify metadata fields
            has_algorithm = 'algorithm' in model_doc
            has_accuracy = 'test_accuracy' in model_doc
            has_categories = 'categories' in model_doc
            has_trained_at = 'trained_at' in model_doc
            
            log_test(
                "Metadata Completeness",
                has_algorithm and has_accuracy and has_categories and has_trained_at,
                f"Algorithm: {model_doc.get('algorithm', 'N/A')}, "
                f"Accuracy: {model_doc.get('test_accuracy', 0)*100:.2f}%"
            )
            
            # Check if recently updated
            updated_at = model_doc.get('updated_at')
            if updated_at:
                log_info(f"Last Updated: {updated_at}")
            
            return model_doc
        else:
            log_test("Model Metadata Exists", False, "No document found")
            return None
            
    except Exception as e:
        log_test("MongoDB Connection", False, f"Error: {str(e)}")
        return None

# =============================================================================
# TEST 6: PHASE 2 REGRESSION TESTING
# =============================================================================

def test_phase2_regression():
    log_section("TEST 6: PHASE 2 REGRESSION TESTING")
    
    # Test Income API
    log_info("Testing Income API...")
    
    try:
        # Get all income
        response = requests.get(f"{BASE_URL}/income", timeout=10)
        log_test(
            "GET /api/income",
            response.status_code == 200,
            f"Status: {response.status_code}"
        )
        
        if response.status_code == 200:
            data = response.json()
            count = data.get('count', 0)
            log_info(f"Found {count} income records")
        
    except Exception as e:
        log_test("GET /api/income", False, f"Error: {str(e)}")
    
    # Test Expense API
    log_info("\nTesting Expense API...")
    
    try:
        # Get all expenses
        response = requests.get(f"{BASE_URL}/expenses", timeout=10)
        log_test(
            "GET /api/expenses",
            response.status_code == 200,
            f"Status: {response.status_code}"
        )
        
        if response.status_code == 200:
            data = response.json()
            count = data.get('count', 0)
            log_info(f"Found {count} expense records")
        
    except Exception as e:
        log_test("GET /api/expenses", False, f"Error: {str(e)}")
    
    # Test Health Check
    log_info("\nTesting Health Check...")
    
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=10)
        log_test(
            "GET /api/health",
            response.status_code == 200,
            f"Status: {response.status_code}"
        )
        
        if response.status_code == 200:
            data = response.json()
            db_connected = data.get('database', {}).get('connected', False)
            log_info(f"Database Connected: {db_connected}")
        
    except Exception as e:
        log_test("GET /api/health", False, f"Error: {str(e)}")

# =============================================================================
# MAIN TEST EXECUTION
# =============================================================================

def main():
    print(f"\n{BLUE}{'=' * 80}")
    print("PHASE 3, STEP 6: END-TO-END VERIFICATION")
    print(f"{'=' * 80}{RESET}\n")
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Backend: {BASE_URL}\n")
    
    # Execute all tests
    training_result = test_model_training()
    
    # Wait a moment for model to be fully saved
    time.sleep(2)
    
    prediction_results = test_category_prediction()
    status_result = test_model_status()
    test_model_persistence()
    mongodb_result = test_mongodb()
    test_phase2_regression()
    
    # Final Summary
    log_section("FINAL TEST SUMMARY")
    
    total_tests = test_results['passed'] + test_results['failed']
    pass_rate = (test_results['passed'] / total_tests * 100) if total_tests > 0 else 0
    
    print(f"Total Tests: {total_tests}")
    print(f"{GREEN}Passed: {test_results['passed']}{RESET}")
    print(f"{RED}Failed: {test_results['failed']}{RESET}")
    print(f"Pass Rate: {pass_rate:.2f}%\n")
    
    if test_results['failed'] == 0:
        print(f"{GREEN}{'=' * 80}")
        print("ALL TESTS PASSED ✓")
        print(f"{'=' * 80}{RESET}\n")
        return 0
    else:
        print(f"{YELLOW}{'=' * 80}")
        print(f"SOME TESTS FAILED ({test_results['failed']} failures)")
        print(f"{'=' * 80}{RESET}\n")
        
        print("Failed Tests:")
        for test in test_results['tests']:
            if not test['passed']:
                print(f"  - {test['name']}: {test['details']}")
        print()
        
        return 1

if __name__ == "__main__":
    exit(main())
