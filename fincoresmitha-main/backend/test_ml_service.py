"""
Comprehensive test script for ML Service Layer.
"""

import sys
import os

# Add backend directory to path
sys.path.insert(0, os.path.dirname(__file__))

from services.ml_service import MLService
from utils.db_connection import test_db_connection
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s - %(message)s'
)

def test_mongodb_connection():
    """Test MongoDB connection."""
    print("\n" + "=" * 70)
    print("TEST 1: MONGODB CONNECTION")
    print("=" * 70)
    
    try:
        success, message = test_db_connection()
        if success:
            print(f"[OK] {message}")
            return True
        else:
            print(f"[WARNING] {message}")
            print("Continuing tests (MongoDB integration will be skipped)...")
            return False
    except Exception as e:
        print(f"[WARNING] MongoDB connection failed: {str(e)}")
        print("Continuing tests (MongoDB integration will be skipped)...")
        return False


def test_model_status_before_training(ml_service):
    """Test getting model status before training."""
    print("\n" + "=" * 70)
    print("TEST 2: MODEL STATUS (BEFORE TRAINING)")
    print("=" * 70)
    
    try:
        status = ml_service.get_model_status()
        
        print(f"\n[OK] Status retrieved successfully")
        print(f"   Is Trained: {status.get('is_trained')}")
        print(f"   Model Name: {status.get('model_name')}")
        print(f"   Status: {status.get('status')}")
        print(f"   MongoDB Stored: {status.get('mongodb_stored')}")
        
        if status.get('is_trained'):
            print(f"   Algorithm: {status.get('algorithm')}")
            print(f"   Trained At: {status.get('trained_at')}")
            print(f"   Test Accuracy: {status.get('test_accuracy', 0):.4f}")
            print(f"   Categories: {len(status.get('categories', []))}")
        
        return True
        
    except Exception as e:
        print(f"\n[FAIL] Failed to get model status: {str(e)}")
        return False


def test_training(ml_service):
    """Test model training."""
    print("\n" + "=" * 70)
    print("TEST 3: MODEL TRAINING")
    print("=" * 70)
    
    try:
        print("\nStarting training (this may take a few seconds)...")
        results = ml_service.train_expense_categorizer()
        
        print(f"\n[OK] Training completed successfully!")
        print(f"\nTraining Results:")
        print(f"   Train Accuracy: {results['train_accuracy']:.4f} ({results['train_accuracy']*100:.2f}%)")
        print(f"   Test Accuracy: {results['test_accuracy']:.4f} ({results['test_accuracy']*100:.2f}%)")
        print(f"   Training Records: {results['training_records']}")
        print(f"   Testing Records: {results['testing_records']}")
        print(f"   Total Records: {results.get('total_records')}")
        print(f"   Categories: {len(results['categories'])} - {', '.join(results['categories'][:5])}...")
        print(f"   Vocabulary Size: {results['vocabulary_size']}")
        print(f"   Algorithm: {results.get('algorithm')}")
        print(f"   Trained At: {results.get('trained_at')}")
        
        if results.get('model_id'):
            print(f"   MongoDB ID: {results['model_id']}")
            print(f"   [OK] Metadata stored in MongoDB")
        else:
            print(f"   [WARNING] Metadata not stored in MongoDB")
        
        return True
        
    except FileNotFoundError as e:
        print(f"\n[FAIL] Training data not found: {str(e)}")
        return False
    
    except Exception as e:
        print(f"\n[FAIL] Training failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_model_status_after_training(ml_service):
    """Test getting model status after training."""
    print("\n" + "=" * 70)
    print("TEST 4: MODEL STATUS (AFTER TRAINING)")
    print("=" * 70)
    
    try:
        status = ml_service.get_model_status()
        
        print(f"\n[OK] Status retrieved successfully")
        print(f"\nModel Status:")
        print(f"   Is Trained: {status.get('is_trained')}")
        print(f"   Model Name: {status.get('model_name')}")
        print(f"   Algorithm: {status.get('algorithm')}")
        print(f"   Version: {status.get('version')}")
        print(f"   Status: {status.get('status')}")
        print(f"   Trained At: {status.get('trained_at')}")
        print(f"   Train Accuracy: {status.get('train_accuracy', 0):.4f}")
        print(f"   Test Accuracy: {status.get('test_accuracy', 0):.4f}")
        print(f"   Training Records: {status.get('training_records')}")
        print(f"   Testing Records: {status.get('testing_records')}")
        print(f"   Categories: {len(status.get('categories', []))}")
        print(f"   Vocabulary Size: {status.get('vocabulary_size')}")
        print(f"   MongoDB Stored: {status.get('mongodb_stored')}")
        
        if status.get('model_id'):
            print(f"   MongoDB ID: {status.get('model_id')}")
        
        # Verify model is trained
        if not status.get('is_trained'):
            print(f"\n[FAIL] Model should be trained but is_trained=False")
            return False
        
        return True
        
    except Exception as e:
        print(f"\n[FAIL] Failed to get model status: {str(e)}")
        return False


def test_predictions(ml_service):
    """Test expense category predictions."""
    print("\n" + "=" * 70)
    print("TEST 5: CATEGORY PREDICTIONS")
    print("=" * 70)
    
    # Test cases
    test_cases = [
        ("Bought groceries at Walmart", "Food"),
        ("Monthly electricity bill payment", "Bills"),
        ("Dinner at Italian restaurant", "Food"),
        ("Uber ride to downtown", "Transport"),
        ("Doctor visit for checkup", "Healthcare"),
        ("New laptop from Best Buy", "Shopping"),
        ("Online Python course", "Education"),
        ("Movie tickets", "Entertainment"),
        ("Hotel booking for vacation", "Travel"),
        ("Haircut at salon", "Personal Care"),
    ]
    
    correct = 0
    total = len(test_cases)
    
    print(f"\nTesting {total} predictions...\n")
    
    for description, expected in test_cases:
        try:
            result = ml_service.predict_expense_category(description)
            
            predicted = result['predicted_category']
            confidence = result['confidence']
            is_correct = predicted == expected
            
            status = "[OK]" if is_correct else "[WRONG]"
            if is_correct:
                correct += 1
            
            print(f"{status} '{description}'")
            print(f"      Expected: {expected}")
            print(f"      Predicted: {predicted} ({confidence:.1%})")
            
            if not is_correct:
                # Show top 3 for incorrect predictions
                probs = result['all_probabilities']
                top_3 = sorted(probs.items(), key=lambda x: x[1], reverse=True)[:3]
                print(f"      Top 3: {', '.join([f'{cat}({prob:.1%})' for cat, prob in top_3])}")
            print()
            
        except Exception as e:
            print(f"[FAIL] Prediction failed for '{description}': {str(e)}\n")
    
    accuracy = correct / total
    print("=" * 70)
    print(f"Prediction Accuracy: {correct}/{total} = {accuracy:.1%}")
    print("=" * 70)
    
    return accuracy >= 0.5  # At least 50% correct


def test_edge_cases(ml_service):
    """Test edge cases and error handling."""
    print("\n" + "=" * 70)
    print("TEST 6: EDGE CASES AND ERROR HANDLING")
    print("=" * 70)
    
    tests_passed = 0
    total_tests = 0
    
    # Test 1: Empty description
    total_tests += 1
    print("\n[6.1] Empty description:")
    try:
        ml_service.predict_expense_category("")
        print("   [FAIL] Should have raised ValueError")
    except ValueError as e:
        print(f"   [OK] Correctly raised ValueError: {str(e)}")
        tests_passed += 1
    except Exception as e:
        print(f"   [FAIL] Unexpected error: {str(e)}")
    
    # Test 2: None description
    total_tests += 1
    print("\n[6.2] None description:")
    try:
        ml_service.predict_expense_category(None)
        print("   [FAIL] Should have raised ValueError")
    except ValueError as e:
        print(f"   [OK] Correctly raised ValueError: {str(e)}")
        tests_passed += 1
    except Exception as e:
        print(f"   [FAIL] Unexpected error: {str(e)}")
    
    # Test 3: Whitespace only
    total_tests += 1
    print("\n[6.3] Whitespace only:")
    try:
        ml_service.predict_expense_category("   ")
        print("   [FAIL] Should have raised ValueError")
    except ValueError as e:
        print(f"   [OK] Correctly raised ValueError: {str(e)}")
        tests_passed += 1
    except Exception as e:
        print(f"   [FAIL] Unexpected error: {str(e)}")
    
    # Test 4: Very long description
    total_tests += 1
    print("\n[6.4] Very long description:")
    try:
        long_desc = "Bought groceries " * 100
        result = ml_service.predict_expense_category(long_desc)
        print(f"   [OK] Handled long description: {result['predicted_category']}")
        tests_passed += 1
    except Exception as e:
        print(f"   [FAIL] Failed: {str(e)}")
    
    # Test 5: Special characters
    total_tests += 1
    print("\n[6.5] Special characters:")
    try:
        result = ml_service.predict_expense_category("Coffee @ Starbucks! $5.99 #yum")
        print(f"   [OK] Handled special chars: {result['predicted_category']}")
        tests_passed += 1
    except Exception as e:
        print(f"   [FAIL] Failed: {str(e)}")
    
    print(f"\n   Edge cases passed: {tests_passed}/{total_tests}")
    return tests_passed == total_tests


def test_mongodb_integration(ml_service, mongodb_available):
    """Test MongoDB metadata storage and retrieval."""
    print("\n" + "=" * 70)
    print("TEST 7: MONGODB METADATA INTEGRATION")
    print("=" * 70)
    
    if not mongodb_available:
        print("\n[SKIP] MongoDB not available, skipping integration test")
        return True
    
    try:
        # Retrieve metadata from MongoDB
        print("\n[7.1] Retrieving metadata from MongoDB:")
        metadata = ml_service.get_model_metadata_from_db()
        
        if metadata:
            print(f"   [OK] Metadata retrieved successfully")
            print(f"   MongoDB ID: {metadata.get('_id')}")
            print(f"   Model Name: {metadata.get('model_name')}")
            print(f"   Algorithm: {metadata.get('algorithm')}")
            print(f"   Version: {metadata.get('version')}")
            print(f"   Status: {metadata.get('status')}")
            print(f"   Train Accuracy: {metadata.get('train_accuracy', 0):.4f}")
            print(f"   Test Accuracy: {metadata.get('test_accuracy', 0):.4f}")
            print(f"   Categories: {len(metadata.get('categories', []))}")
            
            # Verify status function uses MongoDB data
            print("\n[7.2] Verifying get_model_status() uses MongoDB:")
            status = ml_service.get_model_status()
            if status.get('mongodb_stored'):
                print(f"   [OK] Status function reports MongoDB integration")
            else:
                print(f"   [WARNING] Status function doesn't report MongoDB storage")
            
            return True
        else:
            print(f"   [WARNING] No metadata found in MongoDB")
            print(f"   This may be expected if MongoDB storage failed during training")
            return True
        
    except Exception as e:
        print(f"\n[FAIL] MongoDB integration test failed: {str(e)}")
        return False


def run_all_tests():
    """Run all ML service tests."""
    print("\n" + "=" * 70)
    print("ML SERVICE - COMPREHENSIVE TEST SUITE")
    print("=" * 70)
    
    # Initialize service
    ml_service = MLService()
    
    # Test results
    results = []
    
    # Test 1: MongoDB connection
    mongodb_available = test_mongodb_connection()
    
    # Test 2: Model status before training
    results.append(("Model Status (Before)", test_model_status_before_training(ml_service)))
    
    # Test 3: Training
    results.append(("Model Training", test_training(ml_service)))
    
    # Test 4: Model status after training
    results.append(("Model Status (After)", test_model_status_after_training(ml_service)))
    
    # Test 5: Predictions
    results.append(("Category Predictions", test_predictions(ml_service)))
    
    # Test 6: Edge cases
    results.append(("Edge Cases", test_edge_cases(ml_service)))
    
    # Test 7: MongoDB integration
    results.append(("MongoDB Integration", test_mongodb_integration(ml_service, mongodb_available)))
    
    # Summary
    print("\n" + "=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)
    
    for test_name, passed in results:
        status = "[OK] PASS" if passed else "[FAIL] FAIL"
        print(f"{status}: {test_name}")
    
    total = len(results)
    passed = sum(1 for _, p in results if p)
    
    print("\n" + "=" * 70)
    print(f"TOTAL: {passed}/{total} tests passed")
    
    if passed == total:
        print("[SUCCESS] ALL TESTS PASSED!")
    else:
        print("[WARNING] SOME TESTS FAILED")
    
    print("=" * 70)
    
    return passed == total


if __name__ == "__main__":
    try:
        success = run_all_tests()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nTests interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\nFATAL ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
