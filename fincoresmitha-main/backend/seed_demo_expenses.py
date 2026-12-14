"""
Demo Expense Data Seeder for FinCore Analytics.

This script generates realistic demo expense records for testing
the Phase 4 Expense Prediction feature.

IMPORTANT:
- All demo records are prefixed with "DEMO -" for easy identification
- Uses the same schema as real expense records
- Prevents duplicate insertion if run multiple times
- Does NOT affect genuine user expenses

Usage:
    python seed_demo_expenses.py
"""

import sys
import os
import logging
from datetime import datetime, timedelta
from typing import List, Dict
import random

# Add backend directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils.db_connection import get_collection

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class DemoExpenseSeeder:
    """Seeder for demo expense data."""
    
    # Demo identifier prefix
    DEMO_PREFIX = "DEMO -"
    
    # Expense categories matching the application
    CATEGORIES = [
        'Food',
        'Transport',
        'Shopping',
        'Bills',
        'Healthcare',
        'Entertainment'
    ]
    
    # Realistic expense descriptions per category
    DESCRIPTIONS = {
        'Food': [
            'Restaurant dinner',
            'Grocery shopping',
            'Coffee shop',
            'Fast food meal',
            'Pizza delivery',
            'Breakfast cafe',
            'Lunch takeout',
            'Snacks and drinks'
        ],
        'Transport': [
            'Fuel station',
            'Bus fare',
            'Metro card recharge',
            'Taxi ride',
            'Auto rickshaw',
            'Parking fee',
            'Bike service',
            'Vehicle maintenance'
        ],
        'Shopping': [
            'Clothing store',
            'Electronics purchase',
            'Online shopping',
            'Bookstore',
            'Shoes purchase',
            'Accessories',
            'Home decor',
            'Gift items'
        ],
        'Bills': [
            'Electricity bill',
            'Internet bill',
            'Mobile recharge',
            'Water bill',
            'Gas cylinder',
            'Rent payment',
            'DTH recharge',
            'Subscription service'
        ],
        'Healthcare': [
            'Doctor consultation',
            'Medicine purchase',
            'Medical test',
            'Pharmacy',
            'Health checkup',
            'Dental visit',
            'Eye care',
            'Health supplements'
        ],
        'Entertainment': [
            'Movie tickets',
            'Concert tickets',
            'Gaming subscription',
            'Streaming service',
            'Sports event',
            'Museum visit',
            'Amusement park',
            'Books and magazines'
        ]
    }
    
    # Amount ranges per category (min, max) in INR
    AMOUNT_RANGES = {
        'Food': (100, 1200),
        'Transport': (50, 800),
        'Shopping': (500, 5000),
        'Bills': (500, 3000),
        'Healthcare': (200, 2500),
        'Entertainment': (200, 1500)
    }
    
    def __init__(self):
        """Initialize seeder with database connection."""
        self.collection = get_collection('expenses')
        random.seed(42)  # For reproducible demo data
    
    def check_existing_demo_data(self) -> int:
        """
        Check if demo data already exists in the database.
        
        Returns:
            Count of existing demo records
        """
        try:
            count = self.collection.count_documents({
                'title': {'$regex': f'^{self.DEMO_PREFIX}'}
            })
            return count
        except Exception as e:
            logger.error(f"Error checking existing demo data: {str(e)}")
            return 0
    
    def generate_demo_expenses(self, months: int = 3,
                               expenses_per_month: int = 12) -> List[Dict]:
        """
        Generate demo expense records.
        
        Args:
            months: Number of months to generate (default 3)
            expenses_per_month: Average number of expenses per month (default 12)
            
        Returns:
            List of expense documents
        """
        logger.info(f"Generating demo expenses for {months} months")
        
        demo_expenses = []
        
        # Generate expenses for September, October, November 2026
        # Start with September 2026
        start_year = 2026
        start_month = 9
        
        for month_offset in range(months):
            # Calculate current month and year
            year = start_year + (start_month + month_offset - 1) // 12
            month = ((start_month + month_offset - 1) % 12) + 1
            
            # Determine days in month
            if month == 12:
                next_month = datetime(year + 1, 1, 1)
            else:
                next_month = datetime(year, month + 1, 1)
            
            days_in_month = (next_month - datetime(year, month, 1)).days
            
            # Generate 10-15 expenses per month
            num_expenses = random.randint(10, 15)
            
            for _ in range(num_expenses):
                # Random day in the month
                day = random.randint(1, days_in_month)
                expense_date = datetime(year, month, day)
                
                # Random category
                category = random.choice(self.CATEGORIES)
                
                # Random description from category
                description_base = random.choice(self.DESCRIPTIONS[category])
                
                # Random amount within category range
                min_amount, max_amount = self.AMOUNT_RANGES[category]
                amount = round(random.uniform(min_amount, max_amount), 2)
                
                # Create expense document matching schema
                expense = {
                    'title': f'{self.DEMO_PREFIX}{description_base}',
                    'amount': amount,
                    'category': category,
                    'date': expense_date,
                    'description': f'Demo expense record for testing Phase 4 predictions',
                    'is_anomaly': False,
                    'predicted_category': None,
                    'created_at': datetime.utcnow(),
                    'updated_at': datetime.utcnow()
                }
                
                demo_expenses.append(expense)
        
        # Sort by date
        demo_expenses.sort(key=lambda x: x['date'])
        
        logger.info(f"Generated {len(demo_expenses)} demo expense records")
        
        return demo_expenses
    
    def insert_demo_expenses(self, expenses: List[Dict]) -> int:
        """
        Insert demo expenses into the database.
        
        Args:
            expenses: List of expense documents to insert
            
        Returns:
            Number of records inserted
        """
        if not expenses:
            logger.warning("No expenses to insert")
            return 0
        
        try:
            result = self.collection.insert_many(expenses, ordered=False)
            count = len(result.inserted_ids)
            logger.info(f"Successfully inserted {count} demo expense records")
            return count
            
        except Exception as e:
            logger.error(f"Error inserting demo expenses: {str(e)}")
            raise
    
    def print_summary(self, expenses: List[Dict]):
        """
        Print summary of generated demo expenses.
        
        Args:
            expenses: List of expense documents
        """
        if not expenses:
            return
        
        print("\n" + "=" * 70)
        print("DEMO EXPENSE DATA SUMMARY")
        print("=" * 70)
        
        # Date range
        dates = [exp['date'] for exp in expenses]
        print(f"\nDate Range: {min(dates).strftime('%Y-%m-%d')} to {max(dates).strftime('%Y-%m-%d')}")
        
        # Total records
        print(f"Total Records: {len(expenses)}")
        
        # By month
        print("\nExpenses by Month:")
        by_month = {}
        for exp in expenses:
            month_key = exp['date'].strftime('%B %Y')
            if month_key not in by_month:
                by_month[month_key] = {'count': 0, 'total': 0}
            by_month[month_key]['count'] += 1
            by_month[month_key]['total'] += exp['amount']
        
        for month, stats in sorted(by_month.items()):
            print(f"  {month:15s}: {stats['count']:2d} expenses, ₹{stats['total']:>10,.2f} total")
        
        # By category
        print("\nExpenses by Category:")
        by_category = {}
        for exp in expenses:
            cat = exp['category']
            if cat not in by_category:
                by_category[cat] = {'count': 0, 'total': 0}
            by_category[cat]['count'] += 1
            by_category[cat]['total'] += exp['amount']
        
        for category, stats in sorted(by_category.items()):
            avg = stats['total'] / stats['count']
            print(f"  {category:15s}: {stats['count']:2d} expenses, ₹{stats['total']:>10,.2f} total, ₹{avg:>8,.2f} avg")
        
        # Overall statistics
        total_amount = sum(exp['amount'] for exp in expenses)
        avg_amount = total_amount / len(expenses)
        
        print(f"\nOverall Statistics:")
        print(f"  Total Amount: ₹{total_amount:,.2f}")
        print(f"  Average per Expense: ₹{avg_amount:,.2f}")
        print(f"  Min Amount: ₹{min(exp['amount'] for exp in expenses):,.2f}")
        print(f"  Max Amount: ₹{max(exp['amount'] for exp in expenses):,.2f}")
        
        print("\n" + "=" * 70)
    
    def seed(self):
        """
        Main seeding method.
        
        Checks for existing demo data and inserts new data if needed.
        """
        print("\n" + "=" * 70)
        print("FINCORE ANALYTICS - DEMO EXPENSE SEEDER")
        print("=" * 70)
        
        # Check for existing demo data
        existing_count = self.check_existing_demo_data()
        
        if existing_count > 0:
            print(f"\n⚠️  Warning: Found {existing_count} existing demo records in database.")
            print("   Demo data already exists. To avoid duplicates, please run the cleanup script first.")
            print("   Command: python remove_demo_expenses.py")
            
            response = input("\nDo you want to add MORE demo data anyway? (yes/no): ").strip().lower()
            if response not in ['yes', 'y']:
                print("\n❌ Seeding cancelled. No new records added.")
                return
        
        # Generate demo expenses for Sep, Oct, Nov 2026
        demo_expenses = self.generate_demo_expenses(months=3, expenses_per_month=12)
        
        # Print summary
        self.print_summary(demo_expenses)
        
        # Confirm insertion
        print("\n📝 Ready to insert demo expense records into MongoDB.")
        print(f"   Collection: expenses")
        print(f"   Identifier: All titles start with '{self.DEMO_PREFIX}'")
        
        response = input("\nProceed with insertion? (yes/no): ").strip().lower()
        
        if response not in ['yes', 'y']:
            print("\n❌ Seeding cancelled. No records inserted.")
            return
        
        # Insert demo data
        try:
            count = self.insert_demo_expenses(demo_expenses)
            
            print(f"\n✅ Success! Inserted {count} demo expense records.")
            print("\nNext Steps:")
            print("1. Start the Flask backend server")
            print("2. Open the Analytics Dashboard (http://localhost:5173/analytics)")
            print("3. Click 'Train Prediction Model' button")
            print("4. View expense predictions for different forecast horizons")
            print("5. When done testing, run: python remove_demo_expenses.py")
            
        except Exception as e:
            print(f"\n❌ Error: Failed to insert demo expenses: {str(e)}")
            logger.error(f"Seeding failed: {str(e)}")


def main():
    """Main entry point."""
    try:
        seeder = DemoExpenseSeeder()
        seeder.seed()
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Seeding interrupted by user.")
        sys.exit(1)
        
    except Exception as e:
        print(f"\n❌ Fatal error: {str(e)}")
        logger.error(f"Fatal error: {str(e)}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
