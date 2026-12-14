"""
Diagnostic script to identify why analytics dashboard shows no data
despite demo expenses being inserted.
"""

import sys
import os
import json
from datetime import datetime
from bson import json_util

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils.db_connection import get_collection
from config import Config

print('=' * 70)
print('STEP 1: DATABASE CONNECTION VERIFICATION')
print('=' * 70)
print()

# Check configuration
print('1. CONFIGURATION')
print('-' * 70)
print(f'MongoDB URI: {Config.MONGODB_URI[:50]}...')
print(f'Database Name: {Config.MONGODB_DB_NAME}')
print()

# Check actual database connection
print('2. ACTUAL DATABASE CONNECTION')
print('-' * 70)
collection = get_collection('expenses')
print(f'Collection: {collection.name}')
print(f'Database: {collection.database.name}')
print()

# Count records
print('3. EXPENSE RECORD COUNTS')
print('-' * 70)
total = collection.count_documents({})
demo = collection.count_documents({'title': {'$regex': '^DEMO -'}})
real = total - demo

print(f'Total expenses: {total}')
print(f'Demo expenses: {demo}')
print(f'Real expenses: {real}')
print()

# Sample demo record
print('4. SAMPLE DEMO RECORD (Full Structure)')
print('-' * 70)
sample = collection.find_one({'title': {'$regex': '^DEMO -'}})
if sample:
    print(json.dumps(sample, indent=2, default=json_util.default))
    print()
    
    # Check date type
    print('5. DATE FIELD ANALYSIS')
    print('-' * 70)
    print(f"Date field type: {type(sample.get('date'))}")
    print(f"Date value: {sample.get('date')}")
    if isinstance(sample.get('date'), datetime):
        print(f"Date is a Python datetime object ✅")
    elif isinstance(sample.get('date'), str):
        print(f"Date is a string ⚠️")
    else:
        print(f"Date is {type(sample.get('date'))} ⚠️")
    print()
else:
    print('❌ No demo records found!')
    print()

# Check all date formats
print('6. ALL DEMO RECORDS DATE ANALYSIS')
print('-' * 70)
all_demos = list(collection.find({'title': {'$regex': '^DEMO -'}}).limit(5))
for i, doc in enumerate(all_demos, 1):
    date_val = doc.get('date')
    print(f"Record {i}: {doc.get('title')[:30]:30s} | Date: {date_val} | Type: {type(date_val).__name__}")
print()

# Check date range
print('7. DATE RANGE OF DEMO RECORDS')
print('-' * 70)
all_dates = [doc['date'] for doc in collection.find({'title': {'$regex': '^DEMO -'}}, {'date': 1})]
if all_dates:
    if all(isinstance(d, datetime) for d in all_dates):
        print(f"Min date: {min(all_dates)}")
        print(f"Max date: {max(all_dates)}")
        print(f"Total records: {len(all_dates)}")
    else:
        print("⚠️ Warning: Dates are not all datetime objects")
        print(f"Date types found: {set(type(d).__name__ for d in all_dates)}")
else:
    print("No dates found")
print()

print('=' * 70)
print('STEP 1 COMPLETE')
print('=' * 70)
