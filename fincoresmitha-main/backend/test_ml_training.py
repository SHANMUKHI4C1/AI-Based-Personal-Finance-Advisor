"""
Specific test for ML training endpoint.

This test explicitly calls the training endpoint to verify it works correctly.
"""

import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:5000"
ML_BASE = f"{BASE_URL}/api/ml"

GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'


def test_train_endpoint():
    """Test the training endpoint."""
    print(f"\n{BLUE}{'=' * 80}")
    print("ML TRAINING ENDPOINT TEST")
    print(f"{'=' * 80}{RESET}\n")
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Endpoint: POST {ML_BASE}/train-categorizer\n")
    
    try:
        print("Sending training request...")
        print(f"{YELLOW}This may take 10-30 seconds...{RESET}\n")
        
        response = requests.post(f"{ML_BASE}/train-categorizer", timeout=120)
        
        print(f"Status Code: {response.status_code}\n")
        
        if response.status_code == 200:
            data = response.json()
            print(json.dumps(data, indent=2))
            
            result = data.get('data', {})
            
            print(f"\n{GREEN}{'=' * 80}")
            print("TRAINING RESULTS")
            print(f"{'=' * 80}{RESET}")
            print(f"Success: {result.get('success')}")
            print(f"Train Accuracy: {result.get('train_accuracy', 0):.4f} ({result.get('train_accuracy', 0)*100:.2f}%)")
            print(f"Test Accuracy: {result.get('test_accuracy', 0):.4f} ({result.get('test_accuracy', 0)*100:.2f}%)")
            print(f"Training Records: {result.get('training_records')}")
            print(f"Testing Records: {result.get('testing_records')}")
            print(f"Total Records: {result.get('total_records')}")
            print(f"Vocabulary Size: {result.get('vocabulary_size')}")
            print(f"Algorithm: {result.get('algorithm')}")
            print(f"Trained At: {result.get('trained_at')}")
            print(f"Model ID (MongoDB): {result.get('model_id')}")
            
            categories = result.get('categories', [])
            print(f"\nCategories ({len(categories)}):")
            for cat in categories:
                print(f"  - {cat}")
            
            if result.get('classification_report'):
                print(f"\nClassification Report:")
                print(result.get('classification_report'))
            
            print(f"\n{GREEN}✓ TRAINING COMPLETED SUCCESSFULLY{RESET}\n")
            return True
            
        else:
            print(f"{RED}✗ TRAINING FAILED{RESET}")
            print(f"Status Code: {response.status_code}")
            print(response.text)
            return False
            
    except requests.exceptions.Timeout:
        print(f"{RED}✗ REQUEST TIMED OUT (>120s){RESET}\n")
        return False
        
    except Exception as e:
        print(f"{RED}✗ ERROR: {str(e)}{RESET}\n")
        return False


if __name__ == "__main__":
    success = test_train_endpoint()
    exit(0 if success else 1)
