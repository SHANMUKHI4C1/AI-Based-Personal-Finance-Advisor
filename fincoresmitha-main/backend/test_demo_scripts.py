"""
Test script to verify demo expense seeding functionality.

This script tests:
1. Demo expense generation logic
2. Database insertion (without actual insertion)
3. Summary statistics
4. Data validation

Does NOT actually insert demo data - run seed_demo_expenses.py for that.
"""

import sys
import os
from datetime import datetime

# Add backend directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from seed_demo_expenses import DemoExpenseSeeder


def test_demo_generation():
    """Test demo expense generation without database insertion."""
    
    print("=" * 70)
    print("TESTING DEMO EXPENSE GENERATION")
    print("=" * 70)
    
    seeder = DemoExpenseSeeder()
    
    # Test 1: Generate demo expenses
    print("\nTest 1: Generating demo expenses for 3 months...")
    demo_expenses = seeder.generate_demo_expenses(months=3, expenses_per_month=12)
    
    print(f"✅ Generated {len(demo_expenses)} demo expense records")
    
    # Test 2: Validate data structure
    print("\nTest 2: Validating data structure...")
    required_fields = ['title', 'amount', 'category', 'date', 'description', 
                      'is_anomaly', 'predicted_category', 'created_at', 'updated_at']
    
    for i, expense in enumerate(demo_expenses[:3], 1):
        missing = [field for field in required_fields if field not in expense]
        if missing:
            print(f"❌ Record {i} missing fields: {missing}")
        else:
            print(f"✅ Record {i} structure valid")
    
    # Test 3: Validate DEMO prefix
    print("\nTest 3: Validating DEMO prefix...")
    all_have_prefix = all(exp['title'].startswith(seeder.DEMO_PREFIX) for exp in demo_expenses)
    if all_have_prefix:
        print(f"✅ All {len(demo_expenses)} records have '{seeder.DEMO_PREFIX}' prefix")
    else:
        print(f"❌ Some records missing DEMO prefix")
    
    # Test 4: Validate date range
    print("\nTest 4: Validating date range...")
    dates = [exp['date'] for exp in demo_expenses]
    min_date = min(dates)
    max_date = max(dates)
    
    expected_start = datetime(2026, 9, 1)
    expected_end = datetime(2026, 11, 30)
    
    if min_date >= expected_start and max_date <= expected_end:
        print(f"✅ Date range valid: {min_date.strftime('%Y-%m-%d')} to {max_date.strftime('%Y-%m-%d')}")
    else:
        print(f"❌ Date range invalid: {min_date.strftime('%Y-%m-%d')} to {max_date.strftime('%Y-%m-%d')}")
    
    # Test 5: Validate categories
    print("\nTest 5: Validating categories...")
    categories = set(exp['category'] for exp in demo_expenses)
    expected_categories = set(seeder.CATEGORIES)
    
    if categories.issubset(expected_categories):
        print(f"✅ All categories valid: {', '.join(sorted(categories))}")
    else:
        invalid = categories - expected_categories
        print(f"❌ Invalid categories found: {invalid}")
    
    # Test 6: Validate amounts
    print("\nTest 6: Validating amounts...")
    amounts = [exp['amount'] for exp in demo_expenses]
    all_positive = all(amt > 0 for amt in amounts)
    
    if all_positive:
        print(f"✅ All amounts are positive")
        print(f"   Min: ₹{min(amounts):.2f}, Max: ₹{max(amounts):.2f}, Avg: ₹{sum(amounts)/len(amounts):.2f}")
    else:
        print(f"❌ Some amounts are not positive")
    
    # Test 7: Monthly distribution
    print("\nTest 7: Monthly distribution...")
    by_month = {}
    for exp in demo_expenses:
        month_key = exp['date'].strftime('%Y-%m')
        by_month[month_key] = by_month.get(month_key, 0) + 1
    
    for month, count in sorted(by_month.items()):
        status = "✅" if 10 <= count <= 15 else "⚠️"
        print(f"   {status} {month}: {count} expenses")
    
    # Print summary
    seeder.print_summary(demo_expenses)
    
    print("\n" + "=" * 70)
    print("ALL TESTS COMPLETED")
    print("=" * 70)
    print("\nTo actually insert demo data into MongoDB:")
    print("   python seed_demo_expenses.py")
    print("\nTo remove demo data from MongoDB:")
    print("   python remove_demo_expenses.py")


if __name__ == '__main__':
    try:
        test_demo_generation()
    except Exception as e:
        print(f"\n❌ Test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
