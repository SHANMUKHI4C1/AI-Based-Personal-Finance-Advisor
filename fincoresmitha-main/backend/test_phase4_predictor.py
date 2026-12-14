"""
Comprehensive Test Suite for Phase 4.1: Expense Predictor

Tests all components:
- Data preprocessing
- Synthetic data generation
- Model training
- Prediction
- Evaluation metrics
- Edge cases

Run: python test_phase4_predictor.py
"""

import sys
import os
import logging
from datetime import datetime

# Add backend to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s - %(name)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Import modules
from analytics.synthetic_data_generator import generate_test_data, SyntheticExpenseGenerator
from analytics.predictor import ExpensePredictor
from analytics.data_preprocessor import ExpenseDataPreprocessor


def print_header(title):
    """Print formatted header."""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def print_subheader(title):
    """Print formatted subheader."""
    print(f"\n--- {title} ---")


def test_synthetic_data_generation():
    """Test 1: Synthetic Data Generation"""
    print_header("TEST 1: SYNTHETIC DATA GENERATION")
    
    try:
        # Test default generation
        print_subheader("1.1: Generate 12 months of default data")
        df = generate_test_data(months=12)
        
        print(f"✅ Generated {len(df)} months")
        print(f"   Columns: {list(df.columns)}")
        print(f"   Date range: {df['month'].min()} to {df['month'].max()}")
        print(f"   Amount range: ₹{df['total_amount'].min():,.2f} to ₹{df['total_amount'].max():,.2f}")
        print(f"   Average: ₹{df['total_amount'].mean():,.2f}")
        
        # Test different scenarios
        print_subheader("1.2: Test different scenarios")
        scenarios = ['steady_growth', 'steady_decline', 'volatile', 'seasonal', 'flat']
        
        for scenario in scenarios:
            df_scenario = generate_test_data(months=6, scenario=scenario)
            avg = df_scenario['total_amount'].mean()
            std = df_scenario['total_amount'].std()
            print(f"   {scenario:15s}: Avg ₹{avg:>10,.2f}, Std ₹{std:>8,.2f}")
        
        print("\n✅ TEST 1 PASSED: Synthetic data generation working")
        return True
        
    except Exception as e:
        print(f"\n❌ TEST 1 FAILED: {str(e)}")
        logger.exception("Synthetic data generation failed")
        return False


def test_data_preprocessing():
    """Test 2: Data Preprocessing"""
    print_header("TEST 2: DATA PREPROCESSING")
    
    try:
        # Generate synthetic data
        print_subheader("2.1: Create synthetic monthly data")
        df_raw = generate_test_data(months=12)
        print(f"✅ Created {len(df_raw)} months of data")
        
        # Test feature creation
        print_subheader("2.2: Verify time series features")
        required_features = ['month_index', 'month_number', 'moving_avg_3', 'prev_month_amount']
        
        for feature in required_features:
            if feature in df_raw.columns:
                print(f"   ✅ {feature}: present")
            else:
                raise ValueError(f"Missing feature: {feature}")
        
        # Test data sufficiency check
        print_subheader("2.3: Test data sufficiency checker")
        preprocessor = ExpenseDataPreprocessor()
        
        # Test with insufficient data (2 months)
        df_insufficient = generate_test_data(months=2, scenario=None)
        sufficiency = preprocessor.check_data_sufficiency(df_insufficient, min_months=3)
        print(f"   2 months (min 3): sufficient={sufficiency['sufficient']}, status={sufficiency['status']}")
        assert sufficiency['sufficient'] == False, "Should be insufficient"
        
        # Test with minimal data (3 months)
        df_minimal = generate_test_data(months=3)
        sufficiency = preprocessor.check_data_sufficiency(df_minimal, min_months=3)
        print(f"   3 months (min 3): sufficient={sufficiency['sufficient']}, status={sufficiency['status']}")
        assert sufficiency['sufficient'] == True, "Should be sufficient"
        
        # Test with optimal data (12 months)
        sufficiency = preprocessor.check_data_sufficiency(df_raw, min_months=3)
        print(f"   12 months (min 3): sufficient={sufficiency['sufficient']}, status={sufficiency['status']}")
        assert sufficiency['status'] == 'optimal', "Should be optimal"
        
        print("\n✅ TEST 2 PASSED: Data preprocessing working")
        return True
        
    except Exception as e:
        print(f"\n❌ TEST 2 FAILED: {str(e)}")
        logger.exception("Data preprocessing failed")
        return False


def test_model_training():
    """Test 3: Model Training"""
    print_header("TEST 3: MODEL TRAINING")
    
    try:
        # Generate training data
        print_subheader("3.1: Generate training data (12 months)")
        df = generate_test_data(months=12, scenario='steady_growth')
        print(f"✅ Generated {len(df)} months of training data")
        
        # Initialize and train predictor
        print_subheader("3.2: Train Linear Regression model")
        predictor = ExpensePredictor()
        
        result = predictor.train(df, test_size=0.2)
        
        # Verify training results
        assert result['success'] == True, "Training should succeed"
        assert predictor.is_trained == True, "Model should be marked as trained"
        
        print(f"\n✅ Training successful!")
        print(f"   Training months: {result['training_months']}")
        print(f"   Testing months: {result['testing_months']}")
        
        # Display metrics
        print_subheader("3.3: Evaluation metrics")
        metrics = result['metrics']
        print(f"   Train MAE: ₹{metrics['train_mae']:,.2f} ({metrics['train_mae_percentage']:.2f}%)")
        print(f"   Test MAE: ₹{metrics['test_mae']:,.2f} ({metrics['test_mae_percentage']:.2f}%)")
        print(f"   Train RMSE: ₹{metrics['train_rmse']:,.2f}")
        print(f"   Test RMSE: ₹{metrics['test_rmse']:,.2f}")
        print(f"   Train R²: {metrics['train_r2']:.4f}")
        print(f"   Test R²: {metrics['test_r2']:.4f}")
        print(f"   Quality: {metrics['quality']}")
        print(f"   Model: {result['model_equation']}")
        
        print("\n✅ TEST 3 PASSED: Model training working")
        return predictor, result
        
    except Exception as e:
        print(f"\n❌ TEST 3 FAILED: {str(e)}")
        logger.exception("Model training failed")
        return None, None


def test_prediction(predictor):
    """Test 4: Prediction"""
    print_header("TEST 4: PREDICTION")
    
    if predictor is None or not predictor.is_trained:
        print("⚠️  Skipping: Predictor not available")
        return False
    
    try:
        # Test single month prediction
        print_subheader("4.1: Predict next month")
        result_1 = predictor.predict(months_ahead=1)
        
        assert result_1['success'] == True, "Prediction should succeed"
        assert len(result_1['predictions']) == 1, "Should have 1 prediction"
        
        pred = result_1['predictions'][0]
        print(f"✅ Next month prediction:")
        print(f"   Predicted amount: ₹{pred['predicted_amount']:,.2f}")
        print(f"   Confidence interval: ₹{pred['lower_bound']:,.2f} - ₹{pred['upper_bound']:,.2f}")
        print(f"   95% confidence level")
        
        # Test multi-month prediction
        print_subheader("4.2: Predict next 3 months")
        result_3 = predictor.predict(months_ahead=3)
        
        assert len(result_3['predictions']) == 3, "Should have 3 predictions"
        
        print(f"✅ 3-month forecast:")
        for pred in result_3['predictions']:
            print(f"   Month +{pred['month_offset']}: ₹{pred['predicted_amount']:,.2f} "
                  f"(±₹{(pred['upper_bound'] - pred['lower_bound'])/2:,.2f})")
        
        # Test non-negative constraint
        print_subheader("4.3: Verify non-negative predictions")
        for pred in result_3['predictions']:
            assert pred['predicted_amount'] >= 0, "Predictions must be non-negative"
            assert pred['lower_bound'] >= 0, "Lower bound must be non-negative"
        print("✅ All predictions are non-negative")
        
        print("\n✅ TEST 4 PASSED: Prediction working")
        return True
        
    except Exception as e:
        print(f"\n❌ TEST 4 FAILED: {str(e)}")
        logger.exception("Prediction failed")
        return False


def test_model_persistence(predictor):
    """Test 5: Model Save/Load"""
    print_header("TEST 5: MODEL PERSISTENCE")
    
    if predictor is None or not predictor.is_trained:
        print("⚠️  Skipping: Predictor not available")
        return False
    
    try:
        # Save model
        print_subheader("5.1: Save trained model")
        predictor.save_model()
        print("✅ Model saved successfully")
        
        # Create new predictor and load
        print_subheader("5.2: Load saved model")
        new_predictor = ExpensePredictor()
        new_predictor.load_model()
        
        assert new_predictor.is_trained == True, "Loaded model should be trained"
        print("✅ Model loaded successfully")
        
        # Verify predictions match
        print_subheader("5.3: Verify predictions match")
        pred1 = predictor.predict(months_ahead=1)
        pred2 = new_predictor.predict(months_ahead=1)
        
        amount1 = pred1['predictions'][0]['predicted_amount']
        amount2 = pred2['predictions'][0]['predicted_amount']
        
        assert abs(amount1 - amount2) < 0.01, "Predictions should match"
        print(f"✅ Predictions match: ₹{amount1:,.2f} vs ₹{amount2:,.2f}")
        
        print("\n✅ TEST 5 PASSED: Model persistence working")
        return True
        
    except Exception as e:
        print(f"\n❌ TEST 5 FAILED: {str(e)}")
        logger.exception("Model persistence failed")
        return False


def test_edge_cases():
    """Test 6: Edge Cases"""
    print_header("TEST 6: EDGE CASES")
    
    try:
        # Test 6.1: Insufficient data
        print_subheader("6.1: Insufficient data (< 3 months)")
        try:
            df_insufficient = generate_test_data(months=2, scenario=None)
            predictor = ExpensePredictor()
            predictor.train(df_insufficient)
            print("❌ Should have raised error for insufficient data")
            return False
        except ValueError as e:
            print(f"✅ Correctly raised error: {str(e)[:60]}...")
        
        # Test 6.2: Negative prediction handling
        print_subheader("6.2: Negative prediction constraint")
        # Create declining trend that might go negative
        df_decline = generate_test_data(months=12, scenario='steady_decline')
        predictor = ExpensePredictor()
        predictor.train(df_decline)
        
        # Predict far into future
        result = predictor.predict(months_ahead=12)
        
        for pred in result['predictions']:
            if pred['predicted_amount'] < 0:
                print(f"❌ Found negative prediction: ₹{pred['predicted_amount']}")
                return False
        
        print("✅ All predictions remain non-negative despite declining trend")
        
        # Test 6.3: Very high months_ahead
        print_subheader("6.3: Long-term prediction (12 months)")
        result = predictor.predict(months_ahead=12)
        assert len(result['predictions']) == 12, "Should generate 12 predictions"
        print(f"✅ Generated {len(result['predictions'])} predictions")
        if result.get('warning'):
            print(f"   ⚠️  Warning: {result['warning'][:60]}...")
        
        print("\n✅ TEST 6 PASSED: Edge cases handled correctly")
        return True
        
    except Exception as e:
        print(f"\n❌ TEST 6 FAILED: {str(e)}")
        logger.exception("Edge case testing failed")
        return False


def test_different_scenarios():
    """Test 7: Different Spending Scenarios"""
    print_header("TEST 7: DIFFERENT SPENDING SCENARIOS")
    
    scenarios = {
        'steady_growth': 'Steady growth (2-3% per month)',
        'steady_decline': 'Steady decline (2% per month)',
        'volatile': 'High volatility (35% noise)',
        'seasonal': 'Strong seasonality',
        'flat': 'Stable spending (no trend)'
    }
    
    try:
        results = []
        
        for scenario_name, description in scenarios.items():
            print_subheader(f"7.{len(results)+1}: {description}")
            
            # Generate data
            df = generate_test_data(months=12, scenario=scenario_name)
            
            # Train model
            predictor = ExpensePredictor()
            result = predictor.train(df, test_size=0.2)
            
            # Make prediction
            pred_result = predictor.predict(months_ahead=1)
            
            # Store results
            metrics = result['metrics']
            pred_amount = pred_result['predictions'][0]['predicted_amount']
            avg_historical = df['total_amount'].mean()
            
            results.append({
                'scenario': scenario_name,
                'r2': metrics['test_r2'],
                'mae': metrics['test_mae'],
                'quality': metrics['quality'],
                'prediction': pred_amount,
                'historical_avg': avg_historical
            })
            
            print(f"   Test R²: {metrics['test_r2']:.4f} ({metrics['quality']})")
            print(f"   Test MAE: ₹{metrics['test_mae']:,.2f}")
            print(f"   Next month prediction: ₹{pred_amount:,.2f} (avg: ₹{avg_historical:,.2f})")
        
        # Summary
        print_subheader("Summary of all scenarios")
        print(f"{'Scenario':<20} {'R² Score':<10} {'Quality':<12} {'MAE':<12}")
        print("-" * 60)
        for r in results:
            print(f"{r['scenario']:<20} {r['r2']:<10.4f} {r['quality']:<12} ₹{r['mae']:>9,.2f}")
        
        print("\n✅ TEST 7 PASSED: All scenarios handled successfully")
        return True
        
    except Exception as e:
        print(f"\n❌ TEST 7 FAILED: {str(e)}")
        logger.exception("Scenario testing failed")
        return False


def run_all_tests():
    """Run complete test suite"""
    print("\n" + "=" * 70)
    print("  PHASE 4.1: EXPENSE PREDICTOR - COMPREHENSIVE TEST SUITE")
    print("=" * 70)
    print(f"  Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)
    
    results = {}
    
    # Run tests
    results['test_1'] = test_synthetic_data_generation()
    results['test_2'] = test_data_preprocessing()
    predictor, train_result = test_model_training()
    results['test_3'] = train_result is not None
    results['test_4'] = test_prediction(predictor)
    results['test_5'] = test_model_persistence(predictor)
    results['test_6'] = test_edge_cases()
    results['test_7'] = test_different_scenarios()
    
    # Summary
    print_header("TEST SUMMARY")
    
    total_tests = len(results)
    passed_tests = sum(1 for v in results.values() if v)
    failed_tests = total_tests - passed_tests
    
    print(f"\nTotal Tests: {total_tests}")
    print(f"Passed: {passed_tests} ✅")
    print(f"Failed: {failed_tests} ❌")
    print(f"Success Rate: {(passed_tests/total_tests*100):.1f}%")
    
    print("\nDetailed Results:")
    for i, (test_name, passed) in enumerate(results.items(), 1):
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  Test {i}: {test_name:<15} {status}")
    
    if failed_tests == 0:
        print("\n" + "=" * 70)
        print("  🎉 ALL TESTS PASSED! Phase 4.1 implementation complete.")
        print("=" * 70)
        return True
    else:
        print("\n" + "=" * 70)
        print(f"  ⚠️  {failed_tests} TEST(S) FAILED. Review errors above.")
        print("=" * 70)
        return False


if __name__ == '__main__':
    success = run_all_tests()
    sys.exit(0 if success else 1)
