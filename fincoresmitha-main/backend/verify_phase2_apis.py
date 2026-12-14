"""
Verify Phase 2 APIs are working correctly after Phase 3 Step 3 implementation.
"""
import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:5000"

print("=" * 60)
print("PHASE 2 API VERIFICATION")
print("=" * 60)

# Test data
test_income = {
    "title": "Phase3 Verification Test",
    "source": "Testing",
    "amount": 100.00,
    "category": "Other",
    "date": datetime.now().strftime("%Y-%m-%d"),
    "description": "Test income for Phase 3 verification"
}

test_expense = {
    "title": "Phase3 Verification Test",
    "category": "Food",
    "amount": 25.50,
    "date": datetime.now().strftime("%Y-%m-%d"),
    "description": "Test expense for Phase 3 verification"
}

try:
    # Test 1: POST /api/income
    print("\n[TEST 1] POST /api/income")
    response = requests.post(f"{BASE_URL}/api/income", json=test_income)
    if response.status_code == 201:
        print(f"✅ PASS: Status {response.status_code}")
        income_data = response.json()
        print(f"   Created income ID: {income_data.get('_id', 'N/A')}")
        income_id = income_data.get('_id')
    else:
        print(f"❌ FAIL: Status {response.status_code}")
        print(f"   Response: {response.text}")
        income_id = None
    
    # Test 2: GET /api/income
    print("\n[TEST 2] GET /api/income")
    response = requests.get(f"{BASE_URL}/api/income")
    if response.status_code == 200:
        print(f"✅ PASS: Status {response.status_code}")
        incomes = response.json()
        print(f"   Total incomes: {len(incomes)}")
        if income_id:
            found = any(inc.get('_id') == income_id for inc in incomes)
            print(f"   Test income found: {found}")
    else:
        print(f"❌ FAIL: Status {response.status_code}")
        print(f"   Response: {response.text}")
    
    # Test 3: POST /api/expenses
    print("\n[TEST 3] POST /api/expenses")
    response = requests.post(f"{BASE_URL}/api/expenses", json=test_expense)
    if response.status_code == 201:
        print(f"✅ PASS: Status {response.status_code}")
        expense_data = response.json()
        print(f"   Created expense ID: {expense_data.get('_id', 'N/A')}")
        expense_id = expense_data.get('_id')
    else:
        print(f"❌ FAIL: Status {response.status_code}")
        print(f"   Response: {response.text}")
        expense_id = None
    
    # Test 4: GET /api/expenses
    print("\n[TEST 4] GET /api/expenses")
    response = requests.get(f"{BASE_URL}/api/expenses")
    if response.status_code == 200:
        print(f"✅ PASS: Status {response.status_code}")
        expenses = response.json()
        print(f"   Total expenses: {len(expenses)}")
        if expense_id:
            found = any(exp.get('_id') == expense_id for exp in expenses)
            print(f"   Test expense found: {found}")
    else:
        print(f"❌ FAIL: Status {response.status_code}")
        print(f"   Response: {response.text}")
    
    print("\n" + "=" * 60)
    print("PHASE 2 API VERIFICATION COMPLETE")
    print("=" * 60)

except requests.exceptions.ConnectionError:
    print("\n❌ ERROR: Cannot connect to Flask server")
    print("   Please ensure the Flask server is running on http://localhost:5000")
    print("   Run: python app.py")
except Exception as e:
    print(f"\n❌ ERROR: {str(e)}")
