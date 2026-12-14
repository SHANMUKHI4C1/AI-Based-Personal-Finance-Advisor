"""
Data Preprocessor for Expense Prediction Analytics.

This module handles data extraction from MongoDB, cleaning, validation,
and aggregation for time-series forecasting.

Phase 4.1: Core Prediction Engine
"""

import logging
from datetime import datetime
from typing import List, Dict, Tuple, Optional
import pandas as pd
import numpy as np
from utils.db_connection import get_collection

logger = logging.getLogger(__name__)


class ExpenseDataPreprocessor:
    """
    Preprocessor for expense data from MongoDB.
    
    Handles:
    - Data extraction from MongoDB expenses collection
    - Date and amount validation
    - Monthly aggregation
    - Time series preparation
    """
    
    def __init__(self):
        """Initialize preprocessor with MongoDB collection."""
        self.expenses_collection = get_collection('expenses')
    
    def fetch_expenses(self, start_date: Optional[datetime] = None, 
                      end_date: Optional[datetime] = None) -> List[Dict]:
        """
        Fetch expense records from MongoDB.
        
        Args:
            start_date: Optional start date filter
            end_date: Optional end date filter
            
        Returns:
            List of expense documents
        """
        try:
            query = {}
            
            # Apply date filters if provided
            if start_date or end_date:
                query['date'] = {}
                if start_date:
                    query['date']['$gte'] = start_date
                if end_date:
                    query['date']['$lte'] = end_date
            
            # Fetch and sort by date
            expenses = list(self.expenses_collection.find(query).sort('date', 1))
            
            logger.info(f"Fetched {len(expenses)} expense records from MongoDB")
            return expenses
            
        except Exception as e:
            logger.error(f"Error fetching expenses from MongoDB: {str(e)}")
            raise Exception(f"Failed to fetch expense data: {str(e)}")
    
    def convert_to_dataframe(self, expenses: List[Dict]) -> pd.DataFrame:
        """
        Convert MongoDB expense documents to Pandas DataFrame.
        
        Args:
            expenses: List of expense documents
            
        Returns:
            DataFrame with cleaned date and amount columns
            
        Raises:
            ValueError: If data is empty or invalid
        """
        if not expenses:
            logger.warning("No expense data provided")
            return pd.DataFrame(columns=['date', 'amount', 'category', 'title'])
        
        try:
            # Convert to DataFrame
            df = pd.DataFrame(expenses)
            
            # Ensure required columns exist
            required_cols = ['date', 'amount']
            missing_cols = [col for col in required_cols if col not in df.columns]
            if missing_cols:
                raise ValueError(f"Missing required columns: {missing_cols}")
            
            # Convert dates to datetime
            df['date'] = pd.to_datetime(df['date'], errors='coerce')
            
            # Convert amounts to numeric
            df['amount'] = pd.to_numeric(df['amount'], errors='coerce')
            
            # Count invalid records before dropping
            invalid_dates = df['date'].isna().sum()
            invalid_amounts = df['amount'].isna().sum()
            
            if invalid_dates > 0:
                logger.warning(f"Found {invalid_dates} records with invalid dates")
            if invalid_amounts > 0:
                logger.warning(f"Found {invalid_amounts} records with invalid amounts")
            
            # Drop rows with invalid dates or amounts
            df = df.dropna(subset=['date', 'amount'])
            
            # Drop negative or zero amounts (invalid expenses)
            invalid_values = (df['amount'] <= 0).sum()
            if invalid_values > 0:
                logger.warning(f"Removing {invalid_values} records with non-positive amounts")
                df = df[df['amount'] > 0]
            
            # Sort by date
            df = df.sort_values('date').reset_index(drop=True)
            
            logger.info(f"Converted {len(df)} valid expense records to DataFrame")
            
            return df
            
        except Exception as e:
            logger.error(f"Error converting expenses to DataFrame: {str(e)}")
            raise ValueError(f"Failed to process expense data: {str(e)}")
    
    def aggregate_by_month(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Aggregate expenses into monthly totals.
        
        Args:
            df: DataFrame with date and amount columns
            
        Returns:
            DataFrame with monthly aggregation (month, total_amount, count)
            
        Raises:
            ValueError: If DataFrame is empty or missing required columns
        """
        if df.empty:
            logger.warning("Empty DataFrame provided for aggregation")
            return pd.DataFrame(columns=['month', 'total_amount', 'transaction_count'])
        
        try:
            # Create month period column
            df['month'] = df['date'].dt.to_period('M')
            
            # Aggregate by month
            monthly_agg = df.groupby('month').agg({
                'amount': ['sum', 'count', 'mean'],
                'category': lambda x: x.nunique()  # Number of unique categories
            }).reset_index()
            
            # Flatten column names
            monthly_agg.columns = ['month', 'total_amount', 'transaction_count', 
                                  'avg_amount', 'unique_categories']
            
            # Convert Period to timestamp for easier handling
            monthly_agg['month_date'] = monthly_agg['month'].dt.to_timestamp()
            
            # Sort by month
            monthly_agg = monthly_agg.sort_values('month').reset_index(drop=True)
            
            logger.info(f"Aggregated {len(monthly_agg)} monthly records")
            logger.debug(f"Date range: {monthly_agg['month'].min()} to {monthly_agg['month'].max()}")
            
            return monthly_agg
            
        except Exception as e:
            logger.error(f"Error aggregating by month: {str(e)}")
            raise ValueError(f"Failed to aggregate monthly data: {str(e)}")
    
    def fill_missing_months(self, monthly_df: pd.DataFrame) -> pd.DataFrame:
        """
        Fill missing months with zero values to create continuous time series.
        
        Args:
            monthly_df: DataFrame with monthly aggregation
            
        Returns:
            DataFrame with all months filled (no gaps)
        """
        if monthly_df.empty:
            return monthly_df
        
        try:
            # Create complete month range
            min_month = monthly_df['month'].min()
            max_month = monthly_df['month'].max()
            
            all_months = pd.period_range(start=min_month, end=max_month, freq='M')
            
            # Create complete DataFrame
            complete_df = pd.DataFrame({'month': all_months})
            
            # Merge with existing data
            result = complete_df.merge(monthly_df, on='month', how='left')
            
            # Fill missing values with 0
            result['total_amount'] = result['total_amount'].fillna(0)
            result['transaction_count'] = result['transaction_count'].fillna(0).astype(int)
            result['avg_amount'] = result['avg_amount'].fillna(0)
            result['unique_categories'] = result['unique_categories'].fillna(0).astype(int)
            result['month_date'] = result['month'].dt.to_timestamp()
            
            filled_count = result['total_amount'].eq(0).sum()
            if filled_count > 0:
                logger.info(f"Filled {filled_count} missing months with zero values")
            
            return result
            
        except Exception as e:
            logger.error(f"Error filling missing months: {str(e)}")
            return monthly_df
    
    def prepare_time_series_features(self, monthly_df: pd.DataFrame) -> pd.DataFrame:
        """
        Prepare time series features for model training.
        
        Args:
            monthly_df: DataFrame with monthly aggregation
            
        Returns:
            DataFrame with additional feature columns:
            - month_index: Sequential month number (0, 1, 2, ...)
            - month_number: Month of year (1-12)
            - moving_avg_3: 3-month moving average
        """
        if monthly_df.empty:
            return monthly_df
        
        try:
            df = monthly_df.copy()
            
            # Feature 1: Sequential month index (trend feature)
            df['month_index'] = range(len(df))
            
            # Feature 2: Month of year (seasonality feature)
            df['month_number'] = df['month'].apply(lambda x: x.month)
            
            # Feature 3: 3-month moving average (smoothing feature)
            df['moving_avg_3'] = df['total_amount'].rolling(window=3, min_periods=1).mean()
            
            # Feature 4: Previous month's amount (momentum feature)
            df['prev_month_amount'] = df['total_amount'].shift(1).fillna(0)
            
            logger.info("Created time series features")
            
            return df
            
        except Exception as e:
            logger.error(f"Error creating features: {str(e)}")
            return monthly_df
    
    def check_data_sufficiency(self, monthly_df: pd.DataFrame, 
                               min_months: int = 3) -> Dict:
        """
        Check if sufficient historical data exists for prediction.
        
        Args:
            monthly_df: DataFrame with monthly data
            min_months: Minimum number of months required
            
        Returns:
            Dictionary with sufficiency status and details
        """
        if monthly_df.empty:
            return {
                'sufficient': False,
                'current_months': 0,
                'required_months': min_months,
                'recommended_months': 6,
                'status': 'no_data',
                'message': 'No expense data available. Start adding expenses to enable predictions.'
            }
        
        # Count months with actual data (non-zero)
        # Convert numpy.int64 to native Python int for JSON serialization
        actual_months = int((monthly_df['total_amount'] > 0).sum())
        total_months = len(monthly_df)
        
        if actual_months < min_months:
            return {
                'sufficient': False,
                'current_months': int(actual_months),
                'required_months': int(min_months),
                'recommended_months': 6,
                'status': 'insufficient',
                'message': f'Need at least {min_months} months of expense data. Currently have {actual_months} months.',
                'suggestion': 'Continue adding expenses to accumulate more historical data.'
            }
        elif actual_months < 6:
            return {
                'sufficient': True,
                'current_months': int(actual_months),
                'required_months': int(min_months),
                'recommended_months': 6,
                'status': 'minimal',
                'message': f'Predictions possible with {actual_months} months, but 6+ months recommended for better accuracy.',
                'warning': 'Limited data may result in less accurate predictions.'
            }
        else:
            return {
                'sufficient': True,
                'current_months': int(actual_months),
                'required_months': int(min_months),
                'recommended_months': 6,
                'status': 'optimal',
                'message': f'Sufficient data ({actual_months} months) for accurate predictions.'
            }
    
    def preprocess(self, start_date: Optional[datetime] = None,
                  end_date: Optional[datetime] = None,
                  fill_missing: bool = True) -> Tuple[pd.DataFrame, Dict]:
        """
        Complete preprocessing pipeline: fetch → clean → aggregate → prepare features.
        
        Args:
            start_date: Optional start date filter
            end_date: Optional end date filter
            fill_missing: Whether to fill missing months with zeros
            
        Returns:
            Tuple of (processed DataFrame, data sufficiency info)
            
        Raises:
            ValueError: If data processing fails
        """
        logger.info("=" * 60)
        logger.info("STARTING EXPENSE DATA PREPROCESSING")
        logger.info("=" * 60)
        
        try:
            # Step 1: Fetch data from MongoDB
            expenses = self.fetch_expenses(start_date, end_date)
            
            if not expenses:
                sufficiency = self.check_data_sufficiency(pd.DataFrame(), min_months=3)
                return pd.DataFrame(), sufficiency
            
            # Step 2: Convert to DataFrame and clean
            df = self.convert_to_dataframe(expenses)
            
            if df.empty:
                sufficiency = self.check_data_sufficiency(pd.DataFrame(), min_months=3)
                return df, sufficiency
            
            # Step 3: Aggregate by month
            monthly_df = self.aggregate_by_month(df)
            
            # Step 4: Fill missing months (optional)
            if fill_missing:
                monthly_df = self.fill_missing_months(monthly_df)
            
            # Step 5: Create time series features
            monthly_df = self.prepare_time_series_features(monthly_df)
            
            # Step 6: Check data sufficiency
            sufficiency = self.check_data_sufficiency(monthly_df, min_months=3)
            
            logger.info("=" * 60)
            logger.info(f"PREPROCESSING COMPLETE: {len(monthly_df)} monthly records prepared")
            logger.info(f"Data Status: {sufficiency['status'].upper()}")
            logger.info("=" * 60)
            
            return monthly_df, sufficiency
            
        except Exception as e:
            logger.error(f"Preprocessing failed: {str(e)}")
            raise ValueError(f"Data preprocessing failed: {str(e)}")


def preprocess_expenses_for_prediction(start_date: Optional[datetime] = None,
                                      end_date: Optional[datetime] = None) -> Tuple[pd.DataFrame, Dict]:
    """
    Convenience function for expense preprocessing.
    
    Args:
        start_date: Optional start date filter
        end_date: Optional end date filter
        
    Returns:
        Tuple of (processed DataFrame, sufficiency info)
    """
    preprocessor = ExpenseDataPreprocessor()
    return preprocessor.preprocess(start_date, end_date)
