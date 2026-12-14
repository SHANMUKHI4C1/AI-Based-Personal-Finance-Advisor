"""
Analytics Service Layer for FinCore Analytics.

This service wraps the analytics predictor module and provides:
- Expense prediction model training orchestration
- Future expense predictions
- Model status and metadata management
- Historical spending trends retrieval
- Integration with MongoDB for real expense data

Phase 4.2: Service Layer & API Integration
"""

import os
import logging
from datetime import datetime
from typing import Dict, Optional
from analytics.data_preprocessor import preprocess_expenses_for_prediction, ExpenseDataPreprocessor
from analytics.predictor import ExpensePredictor, is_model_trained, get_model_info

logger = logging.getLogger(__name__)


class AnalyticsService:
    """Service class for analytics operations."""
    
    def __init__(self):
        """Initialize analytics service."""
        self.preprocessor = ExpenseDataPreprocessor()
    
    def get_spending_trends(self, start_date: Optional[datetime] = None,
                           end_date: Optional[datetime] = None) -> Dict:
        """
        Retrieve historical monthly expense trends from MongoDB.
        
        Args:
            start_date: Optional start date filter
            end_date: Optional end date filter
            
        Returns:
            Dictionary with:
                - success (bool): Whether operation succeeded
                - monthly_data (list): List of monthly expense records
                - total_months (int): Number of months
                - date_range (dict): Start and end dates
                - summary (dict): Average, min, max amounts
                
        Raises:
            Exception: If data retrieval fails
        """
        logger.info("=" * 60)
        logger.info("ANALYTICS SERVICE: RETRIEVING SPENDING TRENDS")
        logger.info("=" * 60)
        
        try:
            # Preprocess expense data
            monthly_df, sufficiency = preprocess_expenses_for_prediction(start_date, end_date)
            
            if monthly_df.empty:
                logger.warning("No expense data available")
                return {
                    'success': True,
                    'monthly_data': [],
                    'total_months': 0,
                    'date_range': None,
                    'summary': {
                        'avg_monthly_expense': 0,
                        'min_monthly_expense': 0,
                        'max_monthly_expense': 0,
                        'total_expenses': 0
                    },
                    'data_sufficiency': sufficiency,
                    'message': 'No expense data available'
                }
            
            # Convert to list of dictionaries for JSON serialization
            monthly_data = []
            for _, row in monthly_df.iterrows():
                monthly_data.append({
                    'month': str(row['month']),
                    'total_amount': float(row['total_amount']),
                    'transaction_count': int(row['transaction_count']),
                    'avg_amount': float(row['avg_amount']),
                    'unique_categories': int(row['unique_categories'])
                })
            
            # Calculate summary statistics
            summary = {
                'avg_monthly_expense': round(float(monthly_df['total_amount'].mean()), 2),
                'min_monthly_expense': round(float(monthly_df['total_amount'].min()), 2),
                'max_monthly_expense': round(float(monthly_df['total_amount'].max()), 2),
                'total_expenses': round(float(monthly_df['total_amount'].sum()), 2),
                'std_dev': round(float(monthly_df['total_amount'].std()), 2) if len(monthly_df) > 1 else 0
            }
            
            # Date range
            date_range = {
                'start': str(monthly_df['month'].min()),
                'end': str(monthly_df['month'].max())
            }
            
            logger.info(f"Retrieved {len(monthly_data)} months of spending data")
            logger.info(f"Average monthly expense: ₹{summary['avg_monthly_expense']:,.2f}")
            
            return {
                'success': True,
                'monthly_data': monthly_data,
                'total_months': len(monthly_data),
                'date_range': date_range,
                'summary': summary,
                'data_sufficiency': sufficiency
            }
            
        except Exception as e:
            logger.error(f"Failed to retrieve spending trends: {str(e)}")
            raise Exception(f"Failed to retrieve spending trends: {str(e)}")
    
    def train_prediction_model(self, test_size: float = 0.2) -> Dict:
        """
        Train the expense prediction model using real MongoDB data.
        
        Args:
            test_size: Fraction of data for testing (default 0.2)
            
        Returns:
            Dictionary with:
                - success (bool): Whether training succeeded
                - trained_at (str): Training timestamp
                - training_months (int): Number of training samples
                - testing_months (int): Number of test samples
                - metrics (dict): Evaluation metrics
                - model_equation (str): Linear model equation
                - data_source (str): 'mongodb' (real data)
                
        Raises:
            ValueError: If insufficient data or training fails
            Exception: If unexpected error occurs
        """
        logger.info("=" * 60)
        logger.info("ANALYTICS SERVICE: TRAINING PREDICTION MODEL")
        logger.info("=" * 60)
        
        try:
            # Step 1: Preprocess real expense data from MongoDB
            logger.info("Step 1: Preprocessing expense data from MongoDB...")
            monthly_df, sufficiency = preprocess_expenses_for_prediction()
            
            # Step 2: Check data sufficiency
            if not sufficiency['sufficient']:
                error_msg = sufficiency['message']
                logger.error(f"Insufficient data for training: {error_msg}")
                raise ValueError(f"Cannot train model: {error_msg}")
            
            if sufficiency['status'] == 'minimal':
                logger.warning(sufficiency['message'])
            
            logger.info(f"Data status: {sufficiency['status']} ({sufficiency['current_months']} months)")
            
            # Step 3: Train predictor
            logger.info("Step 2: Training Linear Regression predictor...")
            predictor = ExpensePredictor()
            result = predictor.train(monthly_df, test_size=test_size)
            
            # Step 4: Save model
            logger.info("Step 3: Saving trained model...")
            predictor.save_model()
            
            # Step 5: Format response
            response = {
                'success': True,
                'trained_at': result['trained_at'],
                'training_months': result['training_months'],
                'testing_months': result['testing_months'],
                'total_months': result['training_months'] + result['testing_months'],
                'metrics': result['metrics'],
                'model_equation': result['model_equation'],
                'data_source': 'mongodb',
                'data_sufficiency': sufficiency,
                'message': f"Model trained successfully on {result['training_months']} months of real expense data"
            }
            
            logger.info("=" * 60)
            logger.info("MODEL TRAINING COMPLETE")
            logger.info(f"Test R²: {result['metrics']['test_r2']:.4f} ({result['metrics']['quality']})")
            logger.info(f"Test MAE: ₹{result['metrics']['test_mae']:,.2f}")
            logger.info("=" * 60)
            
            return response
            
        except ValueError as e:
            logger.error(f"Validation error during training: {str(e)}")
            raise
            
        except Exception as e:
            logger.error(f"Training failed: {str(e)}")
            raise Exception(f"Model training failed: {str(e)}")
    
    def predict_future_expenses(self, months_ahead: int = 1) -> Dict:
        """
        Generate future monthly expense predictions.
        
        Args:
            months_ahead: Number of months to predict (1-12)
            
        Returns:
            Dictionary with:
                - success (bool): Whether prediction succeeded
                - months_ahead (int): Forecast horizon
                - predictions (list): List of monthly predictions
                - confidence_level (float): Confidence level (0.95)
                - model_equation (str): Linear model equation
                - warning (str): Warning message if applicable
                
        Raises:
            ValueError: If invalid horizon or model not trained
            FileNotFoundError: If model file doesn't exist
            Exception: If prediction fails
        """
        logger.info("=" * 60)
        logger.info(f"ANALYTICS SERVICE: PREDICTING {months_ahead} MONTHS AHEAD")
        logger.info("=" * 60)
        
        try:
            # Step 1: Validate forecast horizon
            if not isinstance(months_ahead, int) or months_ahead < 1:
                raise ValueError("months_ahead must be a positive integer")
            
            if months_ahead > 12:
                raise ValueError("months_ahead cannot exceed 12 months")
            
            # Step 2: Check if model is trained
            if not is_model_trained():
                raise FileNotFoundError(
                    "Prediction model has not been trained yet. "
                    "Please train the model first by calling POST /api/analytics/train"
                )
            
            # Step 3: Load trained model
            logger.info("Loading trained model...")
            predictor = ExpensePredictor()
            predictor.load_model()
            
            # Step 4: Generate predictions
            logger.info(f"Generating predictions for next {months_ahead} month(s)...")
            result = predictor.predict(months_ahead=months_ahead)
            
            # Step 5: Format response
            response = {
                'success': True,
                'months_ahead': result['months_ahead'],
                'predictions': result['predictions'],
                'confidence_level': result['confidence_level'],
                'std_error': result['std_error'],
                'model_equation': result['model_equation'],
                'warning': result.get('warning'),
                'message': f"Generated predictions for next {months_ahead} month(s)"
            }
            
            logger.info(f"Predictions generated successfully")
            for i, pred in enumerate(result['predictions'][:3], 1):  # Log first 3
                logger.info(f"  Month +{i}: ₹{pred['predicted_amount']:,.2f}")
            
            return response
            
        except ValueError as e:
            logger.error(f"Validation error: {str(e)}")
            raise
            
        except FileNotFoundError as e:
            logger.error(f"Model not found: {str(e)}")
            raise
            
        except Exception as e:
            logger.error(f"Prediction failed: {str(e)}")
            raise Exception(f"Failed to generate predictions: {str(e)}")
    
    def get_model_status(self) -> Dict:
        """
        Get current status and metadata of the prediction model.
        
        Returns:
            Dictionary with:
                - is_trained (bool): Whether model is trained
                - model_name (str): Model identifier
                - algorithm (str): Algorithm name
                - trained_at (str): Training timestamp (if trained)
                - metrics (dict): Evaluation metrics (if trained)
                - data_source (str): 'mongodb' or 'unknown'
                - status (str): Model status
                - message (str): Status message
                
        Note:
            If model is not trained, returns minimal status information.
        """
        logger.info("ANALYTICS SERVICE: Getting model status")
        
        try:
            # Check if model files exist
            trained = is_model_trained()
            
            if not trained:
                return {
                    'is_trained': False,
                    'model_name': 'expense_predictor',
                    'algorithm': 'Linear Regression',
                    'status': 'not_trained',
                    'message': 'Prediction model has not been trained yet. Train the model using POST /api/analytics/train',
                    'data_source': None
                }
            
            # Get model metadata
            model_info = get_model_info()
            metadata = model_info.get('metadata', {})
            
            # Format response
            response = {
                'is_trained': True,
                'model_name': 'expense_predictor',
                'algorithm': 'Linear Regression',
                'trained_at': metadata.get('trained_at'),
                'training_months': metadata.get('training_months'),
                'testing_months': metadata.get('testing_months'),
                'total_months': metadata.get('total_months'),
                'train_period': metadata.get('train_period'),
                'test_period': metadata.get('test_period'),
                'model_coefficients': metadata.get('model_coefficients'),
                'metrics': metadata.get('metrics'),
                'data_source': 'mongodb',  # Always MongoDB in Phase 4.2
                'status': 'trained',
                'message': 'Model is trained and ready for predictions'
            }
            
            logger.info(f"Model status: trained on {metadata.get('total_months')} months")
            
            return response
            
        except Exception as e:
            logger.error(f"Failed to get model status: {str(e)}")
            return {
                'is_trained': False,
                'model_name': 'expense_predictor',
                'status': 'error',
                'error': str(e),
                'message': 'Failed to retrieve model status'
            }
    
    def get_model_metrics(self) -> Dict:
        """
        Retrieve the latest model evaluation metrics.
        
        Returns:
            Dictionary with:
                - available (bool): Whether metrics are available
                - metrics (dict): Evaluation metrics (if available)
                - message (str): Status message
                
        Note:
            Returns empty metrics if model is not trained.
        """
        logger.info("ANALYTICS SERVICE: Getting model metrics")
        
        try:
            # Check if model is trained
            if not is_model_trained():
                return {
                    'available': False,
                    'metrics': None,
                    'message': 'Model not trained yet. No metrics available.'
                }
            
            # Get model info
            model_info = get_model_info()
            metadata = model_info.get('metadata', {})
            metrics = metadata.get('metrics', {})
            
            if not metrics:
                return {
                    'available': False,
                    'metrics': None,
                    'message': 'Model metadata does not contain metrics.'
                }
            
            # Format response
            response = {
                'available': True,
                'metrics': metrics,
                'trained_at': metadata.get('trained_at'),
                'training_months': metadata.get('training_months'),
                'testing_months': metadata.get('testing_months'),
                'message': 'Model evaluation metrics retrieved successfully'
            }
            
            logger.info(f"Metrics retrieved: R²={metrics.get('test_r2', 'N/A')}, MAE=₹{metrics.get('test_mae', 'N/A')}")
            
            return response
            
        except Exception as e:
            logger.error(f"Failed to get model metrics: {str(e)}")
            return {
                'available': False,
                'metrics': None,
                'error': str(e),
                'message': 'Failed to retrieve model metrics'
            }
