"""
Step 2 & 3: Test analytics service directly
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print('=' * 70)
print('STEP 2 & 3: ANALYTICS SERVICE DIAGNOSIS')
print('=' * 70)
print()

# Test data preprocessor
print('1. TESTING DATA PREPROCESSOR')
print('-' * 70)

try:
    from analytics.data_preprocessor import preprocess_expenses_for_prediction
    
    print("Calling preprocess_expenses_for_prediction()...")
    monthly_df, sufficiency = preprocess_expenses_for_prediction()
    
    print(f"✅ Preprocessing complete")
    print(f"   Rows returned: {len(monthly_df)}")
    print(f"   Sufficiency status: {sufficiency.get('status')}")
    print(f"   Sufficient: {sufficiency.get('sufficient')}")
    print(f"   Current months: {sufficiency.get('current_months')}")
    print(f"   Message: {sufficiency.get('message')}")
    print()
    
    if not monthly_df.empty:
        print("   Monthly data preview:")
        print(monthly_df[['month', 'total_amount', 'transaction_count']].head())
        print()
    else:
        print("   ⚠️ DataFrame is EMPTY")
        print()
        
except Exception as e:
    print(f"❌ Error: {str(e)}")
    import traceback
    traceback.print_exc()
    print()

# Test analytics service get_spending_trends
print('2. TESTING ANALYTICS SERVICE - get_spending_trends()')
print('-' * 70)

try:
    from services.analytics_service import AnalyticsService
    
    service = AnalyticsService()
    print("Calling service.get_spending_trends()...")
    result = service.get_spending_trends()
    
    print(f"✅ Service call complete")
    print(f"   Success: {result.get('success')}")
    print(f"   Total months: {result.get('total_months')}")
    print(f"   Monthly data count: {len(result.get('monthly_data', []))}")
    print(f"   Message: {result.get('message')}")
    
    if result.get('data_sufficiency'):
        suff = result['data_sufficiency']
        print(f"   Data sufficiency:")
        print(f"     - Status: {suff.get('status')}")
        print(f"     - Sufficient: {suff.get('sufficient')}")
        print(f"     - Current months: {suff.get('current_months')}")
        
    if result.get('monthly_data'):
        print(f"   First 3 months:")
        for month_data in result['monthly_data'][:3]:
            print(f"     - {month_data.get('month')}: ₹{month_data.get('total_amount'):,.2f}")
    print()
        
except Exception as e:
    print(f"❌ Error: {str(e)}")
    import traceback
    traceback.print_exc()
    print()

# Test model status
print('3. TESTING ANALYTICS SERVICE - get_model_status()')
print('-' * 70)

try:
    from services.analytics_service import AnalyticsService
    
    service = AnalyticsService()
    print("Calling service.get_model_status()...")
    result = service.get_model_status()
    
    print(f"✅ Service call complete")
    print(f"   Is trained: {result.get('is_trained')}")
    print(f"   Status: {result.get('status')}")
    print(f"   Message: {result.get('message')}")
    print()
        
except Exception as e:
    print(f"❌ Error: {str(e)}")
    import traceback
    traceback.print_exc()
    print()

print('=' * 70)
print('STEP 2 & 3 COMPLETE')
print('=' * 70)
