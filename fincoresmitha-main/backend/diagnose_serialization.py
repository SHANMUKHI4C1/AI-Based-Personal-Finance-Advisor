"""
Step 5: Identify exact serialization issue
"""

import sys
import os
import json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print('=' * 70)
print('SERIALIZATION ISSUE DIAGNOSIS')
print('=' * 70)
print()

from analytics.data_preprocessor import preprocess_expenses_for_prediction

print("1. Getting preprocessed data...")
monthly_df, sufficiency = preprocess_expenses_for_prediction()

print(f"   DataFrame shape: {monthly_df.shape}")
print()

print("2. Checking data types:")
print(monthly_df.dtypes)
print()

print("3. Sample row values and types:")
for col in monthly_df.columns:
    val = monthly_df[col].iloc[0]
    print(f"   {col:20s}: {type(val).__name__:15s} = {val}")
print()

print("4. Testing JSON serialization of each column:")
for col in monthly_df.columns:
    val = monthly_df[col].iloc[0]
    try:
        json.dumps({col: val})
        print(f"   ✅ {col}: OK")
    except TypeError as e:
        print(f"   ❌ {col}: ERROR - {e}")
print()

print("5. Testing conversion methods:")
row = monthly_df.iloc[0]
print(f"   transaction_count: {row['transaction_count']}")
print(f"   Type before int(): {type(row['transaction_count'])}")
print(f"   Value after int(): {int(row['transaction_count'])}")
print(f"   Type after int(): {type(int(row['transaction_count']))}")
print()

# Try to serialize
print("6. Attempting to serialize converted data:")
try:
    data = {
        'month': str(row['month']),
        'total_amount': float(row['total_amount']),
        'transaction_count': int(row['transaction_count']),
        'avg_amount': float(row['avg_amount']),
        'unique_categories': int(row['unique_categories'])
    }
    result = json.dumps(data)
    print(f"   ✅ Serialization successful")
    print(f"   Result: {result}")
except Exception as e:
    print(f"   ❌ Serialization failed: {e}")
print()

# Check numpy types
print("7. NumPy int64 test:")
numpy_int = np.int64(42)
print(f"   NumPy int64 value: {numpy_int}")
print(f"   Type: {type(numpy_int)}")
try:
    json.dumps({'value': numpy_int})
    print(f"   ✅ Direct serialization: OK")
except TypeError as e:
    print(f"   ❌ Direct serialization: FAILED - {e}")
    
try:
    json.dumps({'value': int(numpy_int)})
    print(f"   ✅ After int() conversion: OK")
except TypeError as e:
    print(f"   ❌ After int() conversion: FAILED - {e}")
print()

print("8. Checking sufficiency object:")
print(f"   Type: {type(sufficiency)}")
print(f"   Keys: {sufficiency.keys()}")
for key, val in sufficiency.items():
    print(f"   {key}: {type(val).__name__} = {val}")
print()

try:
    json.dumps(sufficiency)
    print("   ✅ Sufficiency serialization: OK")
except TypeError as e:
    print(f"   ❌ Sufficiency serialization: FAILED - {e}")
