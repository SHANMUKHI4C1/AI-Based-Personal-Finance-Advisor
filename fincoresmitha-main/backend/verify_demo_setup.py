"""
Quick verification script for demo data setup.
Checks that all components are ready without modifying the database.
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print('=' * 70)
print('PHASE 4 DEMO DATA - QUICK VERIFICATION')
print('=' * 70)
print()

# Test imports
print('Testing imports...')
try:
    from seed_demo_expenses import DemoExpenseSeeder
    from remove_demo_expenses import DemoExpenseRemover
    from utils.db_connection import test_db_connection, get_collection
    print('✅ All imports successful')
except Exception as e:
    print(f'❌ Import error: {e}')
    sys.exit(1)

# Test MongoDB connection
print()
print('Testing MongoDB connection...')
success, msg = test_db_connection()
if success:
    print(f'✅ {msg}')
else:
    print(f'❌ {msg}')
    sys.exit(1)

# Check current demo data count
print()
print('Checking current database state...')
collection = get_collection('expenses')
demo_count = collection.count_documents({'title': {'$regex': '^DEMO -'}})
total_count = collection.count_documents({})
real_count = total_count - demo_count

print(f'   Total expenses: {total_count}')
print(f'   Demo expenses: {demo_count}')
print(f'   Real expenses: {real_count}')

if demo_count > 0:
    print(f'   ⚠️  Warning: {demo_count} demo records already exist')
    print(f'   Consider running: python remove_demo_expenses.py')
else:
    print(f'   ✅ Database clean - ready for demo seeding')

# Test demo generation (without insertion)
print()
print('Testing demo generation logic...')
seeder = DemoExpenseSeeder()
demo_expenses = seeder.generate_demo_expenses(months=3, expenses_per_month=12)
print(f'✅ Generated {len(demo_expenses)} demo expenses')

# Validate
months = set(exp['date'].strftime('%Y-%m') for exp in demo_expenses)
categories = set(exp['category'] for exp in demo_expenses)
all_prefixed = all(exp['title'].startswith('DEMO -') for exp in demo_expenses)
amounts = [exp['amount'] for exp in demo_expenses]

print(f'   Months covered: {", ".join(sorted(months))}')
print(f'   Categories: {len(categories)} unique')
print(f'   All prefixed: {"Yes" if all_prefixed else "No"}')
print(f'   Amount range: ₹{min(amounts):.2f} - ₹{max(amounts):.2f}')
print(f'   Total amount: ₹{sum(amounts):,.2f}')

# Summary
print()
print('=' * 70)
print('VERIFICATION COMPLETE - ALL SYSTEMS READY')
print('=' * 70)
print()
print('Available Commands:')
print('  • Insert demo data:    python seed_demo_expenses.py')
print('  • Remove demo data:    python remove_demo_expenses.py')
print('  • Run full tests:      python test_demo_scripts.py')
print('  • Verify setup:        python verify_demo_setup.py (this script)')
print()
print('Documentation:')
print('  • Detailed guide:      DEMO_DATA_GUIDE.md')
print('  • Quick reference:     README_DEMO_SCRIPTS.md')
print()
