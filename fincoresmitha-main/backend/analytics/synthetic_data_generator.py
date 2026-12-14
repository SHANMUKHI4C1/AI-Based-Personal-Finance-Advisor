"""
Synthetic Data Generator for Testing Expense Predictor.

IMPORTANT: This generates synthetic data for TESTING ONLY.
Never inserts data into the real MongoDB expenses collection.

Phase 4.1: Core Prediction Engine - Testing Support
"""

import logging
from datetime import datetime, timedelta
from typing import List, Dict
import pandas as pd
import numpy as np

logger = logging.getLogger(__name__)


class SyntheticExpenseGenerator:
    """
    Generator for realistic synthetic expense data.
    
    Used exclusively for testing the prediction engine without
    affecting the user's real expense database.
    """
    
    def __init__(self, seed: int = 42):
        """
        Initialize generator with random seed for reproducibility.
        
        Args:
            seed: Random seed for consistent test data generation
        """
        self.seed = seed
        np.random.seed(seed)
        
        # Expense categories with realistic weights
        self.categories = [
            'Food & Dining',
            'Transportation',
            'Shopping',
            'Utilities',
            'Entertainment',
            'Healthcare',
            'Education',
            'Other'
        ]
        
        # Category probability weights (sum to 1.0)
        self.category_weights = [0.30, 0.20, 0.15, 0.12, 0.10, 0.06, 0.05, 0.02]
    
    def generate_monthly_expenses(self, months: int = 12,
                                 base_amount: float = 40000,
                                 trend_rate: float = 0.02,
                                 seasonality: bool = True,
                                 noise_level: float = 0.15) -> pd.DataFrame:
        """
        Generate synthetic monthly expense data with realistic patterns.
        
        Args:
            months: Number of months to generate (default 12)
            base_amount: Base monthly expense amount in ₹ (default 40,000)
            trend_rate: Monthly growth rate (default 0.02 = 2% per month)
            seasonality: Whether to add seasonal variation (default True)
            noise_level: Random noise as fraction of base (default 0.15)
            
        Returns:
            DataFrame with synthetic monthly expense data
        """
        logger.info(f"Generating {months} months of synthetic expense data")
        logger.info(f"Base amount: ₹{base_amount:,.2f}, Trend: {trend_rate*100:.1f}%/month")
        
        # Generate date range (ending today, going backwards)
        end_date = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        start_date = end_date - timedelta(days=30 * months)
        
        dates = pd.date_range(start=start_date, periods=months, freq='MS')
        
        monthly_data = []
        
        for i, date in enumerate(dates):
            # Component 1: Base amount with trend
            trend_component = base_amount * (1 + trend_rate) ** i
            
            # Component 2: Seasonal variation (higher in Dec, lower in Feb)
            if seasonality:
                month_num = date.month
                # Peak in December (12), low in February (2)
                seasonal_factor = 1 + 0.15 * np.sin((month_num - 2) * np.pi / 6)
                seasonal_component = trend_component * seasonal_factor
            else:
                seasonal_component = trend_component
            
            # Component 3: Random noise
            noise = np.random.normal(0, noise_level * base_amount)
            
            # Final amount (ensure positive)
            total_amount = max(seasonal_component + noise, 1000)
            
            monthly_data.append({
                'month': date.to_period('M'),
                'month_date': date,
                'total_amount': round(total_amount, 2),
                'transaction_count': np.random.randint(15, 40),  # 15-40 transactions per month
                'avg_amount': round(total_amount / np.random.randint(15, 40), 2),
                'unique_categories': len(self.categories)
            })
        
        df = pd.DataFrame(monthly_data)
        
        logger.info(f"Generated monthly data: ₹{df['total_amount'].min():,.2f} to ₹{df['total_amount'].max():,.2f}")
        logger.info(f"Average: ₹{df['total_amount'].mean():,.2f}, Std: ₹{df['total_amount'].std():,.2f}")
        
        return df
    
    def generate_daily_expenses(self, months: int = 6,
                               base_daily: float = 1500,
                               weekend_factor: float = 1.3) -> List[Dict]:
        """
        Generate synthetic daily expense transactions.
        
        Args:
            months: Number of months to generate
            base_daily: Average daily expense amount
            weekend_factor: Multiplier for weekend spending
            
        Returns:
            List of expense documents (similar to MongoDB structure)
        """
        logger.info(f"Generating {months} months of daily synthetic expenses")
        
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30 * months)
        
        expenses = []
        current_date = start_date
        
        while current_date <= end_date:
            # Number of transactions per day (1-5)
            num_transactions = np.random.randint(1, 6)
            
            # Weekend spending is typically higher
            is_weekend = current_date.weekday() >= 5
            day_factor = weekend_factor if is_weekend else 1.0
            
            for _ in range(num_transactions):
                # Select category
                category = np.random.choice(self.categories, p=self.category_weights)
                
                # Generate amount based on category
                if category == 'Food & Dining':
                    amount = np.random.uniform(100, 800) * day_factor
                elif category == 'Transportation':
                    amount = np.random.uniform(50, 500)
                elif category == 'Shopping':
                    amount = np.random.uniform(500, 3000)
                elif category == 'Utilities':
                    amount = np.random.uniform(1000, 5000)
                elif category == 'Entertainment':
                    amount = np.random.uniform(200, 1500) * day_factor
                elif category == 'Healthcare':
                    amount = np.random.uniform(500, 5000)
                elif category == 'Education':
                    amount = np.random.uniform(1000, 10000)
                else:  # Other
                    amount = np.random.uniform(100, 2000)
                
                # Create expense document
                expense = {
                    'date': current_date,
                    'amount': round(amount, 2),
                    'category': category,
                    'title': f'{category} - {current_date.strftime("%Y-%m-%d")}',
                    'description': f'Synthetic expense for testing',
                    'is_anomaly': False,
                    'predicted_category': None
                }
                
                expenses.append(expense)
            
            current_date += timedelta(days=1)
        
        logger.info(f"Generated {len(expenses)} synthetic expense transactions")
        
        return expenses
    
    def generate_scenario_data(self, scenario: str = 'steady_growth') -> pd.DataFrame:
        """
        Generate specific scenario data for testing different prediction cases.
        
        Args:
            scenario: One of:
                - 'steady_growth': Consistent upward trend
                - 'steady_decline': Consistent downward trend
                - 'volatile': High variation month-to-month
                - 'seasonal': Strong seasonal pattern
                - 'flat': No trend, stable spending
                
        Returns:
            DataFrame with scenario-specific monthly data
        """
        if scenario == 'steady_growth':
            return self.generate_monthly_expenses(
                months=12, base_amount=35000, trend_rate=0.03,
                seasonality=False, noise_level=0.08
            )
        
        elif scenario == 'steady_decline':
            return self.generate_monthly_expenses(
                months=12, base_amount=50000, trend_rate=-0.02,
                seasonality=False, noise_level=0.08
            )
        
        elif scenario == 'volatile':
            return self.generate_monthly_expenses(
                months=12, base_amount=40000, trend_rate=0.01,
                seasonality=False, noise_level=0.35
            )
        
        elif scenario == 'seasonal':
            return self.generate_monthly_expenses(
                months=12, base_amount=40000, trend_rate=0.01,
                seasonality=True, noise_level=0.10
            )
        
        elif scenario == 'flat':
            return self.generate_monthly_expenses(
                months=12, base_amount=40000, trend_rate=0.0,
                seasonality=False, noise_level=0.08
            )
        
        else:
            raise ValueError(f"Unknown scenario: {scenario}")
    
    def add_time_series_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Add time series features to match preprocessor output.
        
        Args:
            df: DataFrame with basic monthly data
            
        Returns:
            DataFrame with added features matching data_preprocessor format
        """
        df = df.copy()
        
        # Add features (matching data_preprocessor.py)
        df['month_index'] = range(len(df))
        df['month_number'] = df['month'].apply(lambda x: x.month)
        df['moving_avg_3'] = df['total_amount'].rolling(window=3, min_periods=1).mean()
        df['prev_month_amount'] = df['total_amount'].shift(1).fillna(0)
        
        return df


def generate_test_data(months: int = 12, scenario: str = 'steady_growth') -> pd.DataFrame:
    """
    Convenience function to generate test data.
    
    Args:
        months: Number of months to generate
        scenario: Spending pattern scenario
        
    Returns:
        DataFrame ready for predictor training/testing
    """
    generator = SyntheticExpenseGenerator(seed=42)
    
    if scenario:
        df = generator.generate_scenario_data(scenario)
    else:
        df = generator.generate_monthly_expenses(months=months)
    
    # Add features
    df = generator.add_time_series_features(df)
    
    logger.info(f"Test data ready: {len(df)} months")
    
    return df


def generate_daily_test_expenses(months: int = 6) -> List[Dict]:
    """
    Convenience function to generate daily expense transactions for testing.
    
    Args:
        months: Number of months to generate
        
    Returns:
        List of expense documents
    """
    generator = SyntheticExpenseGenerator(seed=42)
    return generator.generate_daily_expenses(months=months)


if __name__ == '__main__':
    # Example usage
    logging.basicConfig(level=logging.INFO)
    
    print("=" * 60)
    print("SYNTHETIC DATA GENERATOR - EXAMPLES")
    print("=" * 60)
    
    # Example 1: Monthly data
    print("\n1. Monthly Data (Steady Growth):")
    monthly_df = generate_test_data(months=12, scenario='steady_growth')
    print(monthly_df[['month', 'total_amount', 'month_index']].head())
    print(f"\nTotal months: {len(monthly_df)}")
    print(f"Amount range: ₹{monthly_df['total_amount'].min():,.2f} - ₹{monthly_df['total_amount'].max():,.2f}")
    
    # Example 2: Different scenarios
    print("\n2. Scenario Comparison:")
    for scenario in ['steady_growth', 'steady_decline', 'volatile', 'seasonal', 'flat']:
        df = generate_test_data(months=6, scenario=scenario)
        avg = df['total_amount'].mean()
        std = df['total_amount'].std()
        print(f"{scenario:20s}: Avg ₹{avg:>10,.2f}, Std ₹{std:>8,.2f}")
    
    print("\n" + "=" * 60)
