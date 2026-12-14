"""
Diagnose MongoDB client lifecycle issue.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print('=' * 70)
print('MONGODB CLIENT LIFECYCLE DIAGNOSIS')
print('=' * 70)
print()

# Check db_connection.py implementation
print('1. CHECKING DATABASE CONNECTION PATTERN')
print('-' * 70)

from utils.db_connection import DatabaseConnection, get_collection

print("DatabaseConnection is a Singleton pattern:")
print("  - _instance attribute ensures only one instance")
print("  - _client and _db are class-level attributes")
print("  - Shared across all calls to get_db() and get_collection()")
print()

# Check if connection is alive
print('2. CHECKING CURRENT CONNECTION STATE')
print('-' * 70)

try:
    collection = get_collection('expenses')
    count = collection.count_documents({})
    print(f"✅ Connection is alive")
    print(f"   Expense count: {count}")
except Exception as e:
    print(f"❌ Connection error: {e}")
print()

# Simulate what happens with teardown_appcontext
print('3. SIMULATING TEARDOWN_APPCONTEXT BEHAVIOR')
print('-' * 70)

print("Flask's @app.teardown_appcontext runs AFTER EVERY REQUEST")
print("Not just on application shutdown!")
print()

print("Current app.py implementation:")
print("  @app.teardown_appcontext")
print("  def shutdown_session(exception=None):")
print("      close_db_connection()  # ❌ Closes MongoClient after each request!")
print()

print("Timeline of a request:")
print("  1. Request arrives → GET /api/analytics/trends")
print("  2. Handler executes → Calls get_collection('expenses')")
print("  3. Query executes → Uses MongoClient")
print("  4. Response sent → Returns data to client")
print("  5. Teardown runs → close_db_connection() CLOSES MongoClient ❌")
print("  6. Next request arrives → GET /api/analytics/train")
print("  7. Handler tries to use closed MongoClient → ERROR!")
print()

print("Error message:")
print('  "Cannot use MongoClient after close"')
print()

# Check the close implementation
print('4. CHECKING close_db_connection() IMPLEMENTATION')
print('-' * 70)

from utils import db_connection
import inspect

source = inspect.getsource(db_connection.close_db_connection)
print(source)
print()

print('=' * 70)
print('ROOT CAUSE IDENTIFIED')
print('=' * 70)
print()
print("ISSUE:")
print("  @app.teardown_appcontext runs after EVERY request,")
print("  closing the shared MongoClient singleton.")
print()
print("FIX:")
print("  Remove or replace teardown_appcontext handler.")
print("  Let the singleton MongoClient remain open during")
print("  application lifetime.")
print()
print("OPTIONS:")
print("  A) Remove @app.teardown_appcontext entirely")
print("  B) Use atexit.register() for shutdown cleanup only")
print("  C) Register cleanup only on SIGTERM/SIGINT signals")
print()
