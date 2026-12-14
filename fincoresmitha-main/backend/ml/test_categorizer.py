"""
Comprehensive test script for the expense categorizer module.
"""

import os
import sys
from categorizer import (
    train_categorizer,
    predict_category,
    load_model,
    get_model_info,
    is_model_trained
)

def test_training():
    """Test model training."""
    print("\n" + "=" * 70)
    print("TEST 1: MODEL TRAINING")
    print("=" * 70)
    
    training_data_path = os.path.join(
        os.path.dirname(__file__),
        'training_data',
        'expense_training_data.csv'
    )
    
    try:
        results = train_categorizer(training_data_path)
        print(f"\n[OK] Training completed successfully")
        print(f"   Train Accuracy: {results['train_accuracy']:.4f} ({results['train_accuracy']*100:.2f}%)")
        print(f"   Test Accuracy: {results['test_accuracy']:.4f} ({results['test_accuracy']*100:.2f}%)")
        print(f"   Training Records: {results['training_records']}")
        print(f"   Testing Records: {results['testing_records']}")
        print(f"   Categories: {', '.join(results['categories'])}")
        print(f"   Vocabulary Size: {results['vocabulary_size']}")
        return True
    except Exception as e:
        print(f"\n[FAIL] Training failed: {str(e)}")
        return False


def test_model_info():
    """Test getting model information."""
    print("\n" + "=" * 70)
    print("TEST 2: MODEL INFORMATION")
    print("=" * 70)
    
    try:
        info = get_model_info()
        print(f"\n[OK] Model info retrieved")
        print(f"   Is Trained: {info['is_trained']}")
        if info['is_trained']:
            metadata = info['metadata']
            print(f"   Algorithm: {metadata['algorithm']}")
            print(f"   Trained At: {metadata['trained_at']}")
            print(f"   Test Accuracy: {metadata['test_accuracy']:.4f}")
            print(f"   Categories: {len(metadata['categories'])}")
        return True
    except Exception as e:
        print(f"\n[FAIL] Failed to get model info: {str(e)}")
        return False


def test_predictions():
    """Test predictions on diverse descriptions."""
    print("\n" + "=" * 70)
    print("TEST 3: PREDICTION ACCURACY (30 NEW DESCRIPTIONS)")
    print("=" * 70)
    
    # Test cases with expected categories
    test_cases = [
        # Food category
        ("Bought groceries at Target", "Food"),
        ("Dinner at Italian restaurant", "Food"),
        ("Coffee and donuts from bakery", "Food"),
        
        # Transport category
        ("Took Lyft to downtown", "Transport"),
        ("Monthly subway pass", "Transport"),
        ("Car gasoline refill", "Transport"),
        
        # Healthcare category
        ("Visited dentist for cleaning", "Healthcare"),
        ("Prescription medicine at pharmacy", "Healthcare"),
        ("Annual physical exam", "Healthcare"),
        
        # Shopping category
        ("Purchased laptop from Apple Store", "Shopping"),
        ("New running shoes from Nike", "Shopping"),
        ("Books ordered from Amazon", "Shopping"),
        
        # Bills category
        ("Paid monthly electric bill", "Bills"),
        ("Water utility payment", "Bills"),
        ("Internet subscription fee", "Bills"),
        
        # Education category
        ("Online Python programming course", "Education"),
        ("College textbooks purchase", "Education"),
        ("Workshop registration fee", "Education"),
        
        # Entertainment category
        ("Concert tickets for rock band", "Entertainment"),
        ("Movie night at cinema", "Entertainment"),
        ("Bowling with friends", "Entertainment"),
        
        # Travel category
        ("Hotel booking in Paris", "Travel"),
        ("Flight tickets to London", "Travel"),
        ("Travel insurance for trip", "Travel"),
        
        # Personal Care category
        ("Haircut and styling at salon", "Personal Care"),
        ("Spa treatment and massage", "Personal Care"),
        ("Makeup products shopping", "Personal Care"),
        
        # Housing category
        ("Monthly apartment rent", "Housing"),
        ("Plumbing repair service", "Housing"),
        ("Home cleaning supplies", "Housing"),
    ]
    
    correct = 0
    total = len(test_cases)
    
    print(f"\nTesting {total} predictions...")
    print("-" * 70)
    
    for description, expected_category in test_cases:
        try:
            result = predict_category(description)
            predicted = result['predicted_category']
            confidence = result['confidence']
            
            is_correct = predicted == expected_category
            status = "[OK]" if is_correct else "[FAIL]"
            
            if is_correct:
                correct += 1
            
            print(f"\n{status} Description: {description}")
            print(f"   Expected: {expected_category}")
            print(f"   Predicted: {predicted} ({confidence:.1%})")
            
            if not is_correct:
                # Show top 3 for incorrect predictions
                probs = result['all_probabilities']
                top_3 = sorted(probs.items(), key=lambda x: x[1], reverse=True)[:3]
                print(f"   Top 3: {', '.join([f'{cat}({prob:.1%})' for cat, prob in top_3])}")
            
        except Exception as e:
            print(f"\n[FAIL] Prediction failed for '{description}': {str(e)}")
    
    accuracy = correct / total
    print("\n" + "=" * 70)
    print(f"PREDICTION ACCURACY: {correct}/{total} = {accuracy:.1%}")
    print("=" * 70)
    
    return accuracy >= 0.5  # At least 50% accuracy


def test_edge_cases():
    """Test edge cases and error handling."""
    print("\n" + "=" * 70)
    print("TEST 4: EDGE CASES AND ERROR HANDLING")
    print("=" * 70)
    
    tests_passed = 0
    total_tests = 0
    
    # Test 1: Empty description
    total_tests += 1
    print("\n[4.1] Empty description:")
    try:
        predict_category("")
        print("   [FAIL] Should have raised ValueError")
    except ValueError as e:
        print(f"   [OK] Correctly raised ValueError: {str(e)}")
        tests_passed += 1
    except Exception as e:
        print(f"   [FAIL] Unexpected error: {str(e)}")
    
    # Test 2: None description
    total_tests += 1
    print("\n[4.2] None description:")
    try:
        predict_category(None)
        print("   [FAIL] Should have raised ValueError")
    except ValueError as e:
        print(f"   [OK] Correctly raised ValueError: {str(e)}")
        tests_passed += 1
    except Exception as e:
        print(f"   [FAIL] Unexpected error: {str(e)}")
    
    # Test 3: Whitespace only
    total_tests += 1
    print("\n[4.3] Whitespace only:")
    try:
        predict_category("   ")
        print("   [FAIL] Should have raised ValueError")
    except ValueError as e:
        print(f"   [OK] Correctly raised ValueError: {str(e)}")
        tests_passed += 1
    except Exception as e:
        print(f"   [FAIL] Unexpected error: {str(e)}")
    
    # Test 4: Very long description
    total_tests += 1
    print("\n[4.4] Very long description:")
    try:
        long_desc = "Bought groceries " * 50
        result = predict_category(long_desc)
        print(f"   [OK] Handled long description: {result['predicted_category']}")
        tests_passed += 1
    except Exception as e:
        print(f"   [FAIL] Failed: {str(e)}")
    
    # Test 5: Special characters
    total_tests += 1
    print("\n[4.5] Special characters:")
    try:
        result = predict_category("Cøffee @ Starbucks! $5.99 #yum")
        print(f"   [OK] Handled special chars: {result['predicted_category']}")
        tests_passed += 1
    except Exception as e:
        print(f"   [FAIL] Failed: {str(e)}")
    
    # Test 6: Numbers only
    total_tests += 1
    print("\n[4.6] Numbers only:")
    try:
        result = predict_category("12345")
        print(f"   [OK] Handled numbers: {result['predicted_category']}")
        tests_passed += 1
    except Exception as e:
        print(f"   [FAIL] Failed: {str(e)}")
    
    print(f"\n   Edge cases passed: {tests_passed}/{total_tests}")
    return tests_passed == total_tests


def test_model_reload():
    """Test model persistence and reload."""
    print("\n" + "=" * 70)
    print("TEST 5: MODEL PERSISTENCE AND RELOAD")
    print("=" * 70)
    
    try:
        # Test is_model_trained()
        print("\n[5.1] Check if model is trained:")
        trained = is_model_trained()
        print(f"   [OK] is_model_trained() = {trained}")
        
        # Load model
        print("\n[5.2] Load model from disk:")
        model, vectorizer, metadata = load_model()
        print(f"   [OK] Model loaded successfully")
        print(f"   Algorithm: {metadata['algorithm']}")
        print(f"   Test Accuracy: {metadata['test_accuracy']:.4f}")
        
        # Verify prediction still works
        print("\n[5.3] Test prediction after reload:")
        result = predict_category("Coffee at Starbucks")
        print(f"   [OK] Prediction: {result['predicted_category']} ({result['confidence']:.1%})")
        
        return True
    except Exception as e:
        print(f"\n   [FAIL] Failed: {str(e)}")
        return False


def run_all_tests():
    """Run all tests."""
    print("\n" + "=" * 70)
    print("EXPENSE CATEGORIZER - COMPREHENSIVE TEST SUITE")
    print("=" * 70)
    
    results = []
    
    # Run tests
    results.append(("Training", test_training()))
    results.append(("Model Info", test_model_info()))
    results.append(("Predictions", test_predictions()))
    results.append(("Edge Cases", test_edge_cases()))
    results.append(("Model Reload", test_model_reload()))
    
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
        print("⚠️  SOME TESTS FAILED")
    
    print("=" * 70)
    
    return passed == total


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)

