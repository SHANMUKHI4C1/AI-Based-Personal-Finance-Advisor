"""
Demo Expense Data Cleanup Script for FinCore Analytics.

This script removes ONLY demo expense records (prefixed with "DEMO -")
from the MongoDB expenses collection. It does NOT delete genuine user expenses.

IMPORTANT:
- Only deletes records where title starts with "DEMO -"
- Does NOT affect real user expense records
- Shows preview before deletion for safety

Usage:
    python remove_demo_expenses.py
"""

import sys
import os
import logging
from datetime import datetime

# Add backend directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils.db_connection import get_collection

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class DemoExpenseRemover:
    """Remover for demo expense data."""
    
    # Demo identifier prefix (must match seeder)
    DEMO_PREFIX = "DEMO -"
    
    def __init__(self):
        """Initialize remover with database connection."""
        self.collection = get_collection('expenses')
    
    def find_demo_expenses(self):
        """
        Find all demo expense records in the database.
        
        Returns:
            List of demo expense documents
        """
        try:
            query = {'title': {'$regex': f'^{self.DEMO_PREFIX}'}}
            demo_expenses = list(self.collection.find(query).sort('date', 1))
            return demo_expenses
            
        except Exception as e:
            logger.error(f"Error finding demo expenses: {str(e)}")
            raise
    
    def print_demo_summary(self, expenses):
        """
        Print summary of demo expenses found.
        
        Args:
            expenses: List of demo expense documents
        """
        if not expenses:
            print("\n📭 No demo expense records found in the database.")
            return
        
        print("\n" + "=" * 70)
        print("DEMO EXPENSE RECORDS FOUND")
        print("=" * 70)
        
        # Total records
        print(f"\nTotal Demo Records: {len(expenses)}")
        
        # Date range
        dates = [exp['date'] for exp in expenses]
        print(f"Date Range: {min(dates).strftime('%Y-%m-%d')} to {max(dates).strftime('%Y-%m-%d')}")
        
        # By month
        print("\nDemo Expenses by Month:")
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
        print("\nDemo Expenses by Category:")
        by_category = {}
        for exp in expenses:
            cat = exp['category']
            if cat not in by_category:
                by_category[cat] = {'count': 0, 'total': 0}
            by_category[cat]['count'] += 1
            by_category[cat]['total'] += exp['amount']
        
        for category, stats in sorted(by_category.items()):
            print(f"  {category:15s}: {stats['count']:2d} expenses, ₹{stats['total']:>10,.2f} total")
        
        # Sample records
        print("\nSample Demo Records (first 5):")
        for i, exp in enumerate(expenses[:5], 1):
            date_str = exp['date'].strftime('%Y-%m-%d')
            print(f"  {i}. {date_str} | {exp['category']:12s} | ₹{exp['amount']:>8,.2f} | {exp['title']}")
        
        if len(expenses) > 5:
            print(f"  ... and {len(expenses) - 5} more records")
        
        print("\n" + "=" * 70)
    
    def remove_demo_expenses(self):
        """
        Remove all demo expense records from the database.
        
        Returns:
            Number of records deleted
        """
        try:
            query = {'title': {'$regex': f'^{self.DEMO_PREFIX}'}}
            result = self.collection.delete_many(query)
            count = result.deleted_count
            logger.info(f"Deleted {count} demo expense records")
            return count
            
        except Exception as e:
            logger.error(f"Error deleting demo expenses: {str(e)}")
            raise
    
    def verify_real_expenses_safe(self):
        """
        Verify that real (non-demo) expenses exist and are unaffected.
        
        Returns:
            Count of real expenses
        """
        try:
            # Count expenses that do NOT start with DEMO_PREFIX
            query = {'title': {'$not': {'$regex': f'^{self.DEMO_PREFIX}'}}}
            real_count = self.collection.count_documents(query)
            return real_count
            
        except Exception as e:
            logger.error(f"Error checking real expenses: {str(e)}")
            return -1
    
    def cleanup(self):
        """
        Main cleanup method.
        
        Finds and removes demo expense records with user confirmation.
        """
        print("\n" + "=" * 70)
        print("FINCORE ANALYTICS - DEMO EXPENSE CLEANUP")
        print("=" * 70)
        
        # Find demo expenses
        print("\n🔍 Searching for demo expense records...")
        demo_expenses = self.find_demo_expenses()
        
        if not demo_expenses:
            print("\n✅ No demo expense records found. Database is clean.")
            return
        
        # Show summary
        self.print_demo_summary(demo_expenses)
        
        # Safety check: Verify real expenses exist
        real_count = self.verify_real_expenses_safe()
        if real_count > 0:
            print(f"\n✅ Safety Check: Found {real_count} genuine (non-demo) expense records.")
            print("   These will NOT be affected by the cleanup.")
        elif real_count == 0:
            print(f"\n⚠️  Safety Check: No genuine expense records found.")
            print("   Only demo records exist in the database.")
        
        # Confirm deletion
        print(f"\n⚠️  WARNING: This will permanently delete {len(demo_expenses)} demo expense records.")
        print(f"   Only records with titles starting with '{self.DEMO_PREFIX}' will be removed.")
        print("   Your genuine expense records will remain untouched.")
        
        response = input("\nProceed with deletion? (yes/no): ").strip().lower()
        
        if response not in ['yes', 'y']:
            print("\n❌ Cleanup cancelled. No records deleted.")
            return
        
        # Delete demo records
        try:
            count = self.remove_demo_expenses()
            
            print(f"\n✅ Success! Deleted {count} demo expense records.")
            
            # Verify real expenses still exist
            remaining_real = self.verify_real_expenses_safe()
            if real_count > 0:
                if remaining_real == real_count:
                    print(f"✅ Verified: All {remaining_real} genuine expense records are intact.")
                else:
                    print(f"⚠️  Warning: Real expense count changed ({real_count} → {remaining_real})")
            
            print("\nDemo data cleanup complete!")
            
        except Exception as e:
            print(f"\n❌ Error: Failed to delete demo expenses: {str(e)}")
            logger.error(f"Cleanup failed: {str(e)}")


def main():
    """Main entry point."""
    try:
        remover = DemoExpenseRemover()
        remover.cleanup()
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Cleanup interrupted by user.")
        sys.exit(1)
        
    except Exception as e:
        print(f"\n❌ Fatal error: {str(e)}")
        logger.error(f"Fatal error: {str(e)}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
