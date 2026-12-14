"""
Expense Predictor using Linear Regression.

This module implements time-series forecasting for monthly expense prediction
using scikit-learn LinearRegression with chronological train/test split.

Phase 4.1: Core Prediction Engine
"""

import os
import json
import logging
from datetime import datetime
from typing import Dict, List, Tuple, Optional
import pandas as pd
import numpy as np
import joblib
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

logger = logging.getLogger(__name__)

# Model paths
MODEL_DIR = os.path.join(os.path.dirname(__file__), 'models')
MODEL_PATH = os.path.join(MODEL_DIR, 'expense_predictor.pkl')
METADATA_PATH = os.path.join(MODEL_DIR, 'predictor_metadata.json')

# Global variables for loaded model
_model = None
_metadata = None


class ExpensePredictor:
    """
    Linear Regression-based expense predictor.
    
    Predicts future monthly expense totals based on historical trends.
    Uses chronological time index as feature to capture spending trends.
    """
    
    def __init__(self):
        """Initialize predictor."""
        self.model = LinearRegression()
        self.is_trained = False
        self.metadata = {}
        self.train_data = None
        self.test_data = None
        self.last_month_index = None
    
    def prepare_training_data(self, monthly_df: pd.DataFrame, 
                             test_size: float = 0.2) -> Tuple[np.ndarray, np.ndarray, 
                                                              np.ndarray, np.ndarray]:
        """
        Prepare training and test data with chronological split.
        
        IMPORTANT: Uses chronological split (not random) to avoid data leakage
        in time series prediction.
        
        Args:
            monthly_df: DataFrame with monthly expense data and features
            test_size: Fraction of data to use for testing (default 0.2)
            
        Returns:
            Tuple of (X_train, X_test, y_train, y_test)
            
        Raises:
            ValueError: If insufficient data or missing required columns
        """
        if monthly_df.empty:
            raise ValueError("Cannot prepare training data: DataFrame is empty")
        
        if 'month_index' not in monthly_df.columns:
            raise ValueError("month_index feature not found. Run data preprocessing first.")
        
        if 'total_amount' not in monthly_df.columns:
            raise ValueError("total_amount target not found. Run data preprocessing first.")
        
        try:
            # Use month_index as the primary feature (captures trend over time)
            X = monthly_df[['month_index']].values
            y = monthly_df['total_amount'].values
            
            # Chronological split (last test_size% becomes test set)
            split_index = int(len(X) * (1 - test_size))
            
            if split_index < 2:
                raise ValueError(f"Insufficient data for train/test split. Need at least 3 months, have {len(X)}")
            
            X_train = X[:split_index]
            X_test = X[split_index:]
            y_train = y[:split_index]
            y_test = y[split_index:]
            
            logger.info(f"Training data: {len(X_train)} months")
            logger.info(f"Test data: {len(X_test)} months")
            logger.info(f"Train period: index {X_train[0][0]:.0f} to {X_train[-1][0]:.0f}")
            logger.info(f"Test period: index {X_test[0][0]:.0f} to {X_test[-1][0]:.0f}")
            
            # Store for later use
            self.train_data = monthly_df.iloc[:split_index].copy()
            self.test_data = monthly_df.iloc[split_index:].copy()
            
            return X_train, X_test, y_train, y_test
            
        except Exception as e:
            logger.error(f"Error preparing training data: {str(e)}")
            raise ValueError(f"Failed to prepare training data: {str(e)}")
    
    def train(self, monthly_df: pd.DataFrame, test_size: float = 0.2) -> Dict:
        """
        Train Linear Regression model on historical expense data.
        
        Args:
            monthly_df: DataFrame with preprocessed monthly expense data
            test_size: Fraction of data for testing (default 0.2)
            
        Returns:
            Dictionary with training results and evaluation metrics
            
        Raises:
            ValueError: If training fails
        """
        logger.info("=" * 60)
        logger.info("TRAINING EXPENSE PREDICTOR (LINEAR REGRESSION)")
        logger.info("=" * 60)
        
        try:
            # Prepare data
            X_train, X_test, y_train, y_test = self.prepare_training_data(
                monthly_df, test_size
            )
            
            # Train model
            logger.info("Fitting Linear Regression model...")
            self.model.fit(X_train, y_train)
            logger.info("✅ Model training complete")
            
            # Make predictions
            y_train_pred = self.model.predict(X_train)
            y_test_pred = self.model.predict(X_test)
            
            # Evaluate model
            metrics = self._evaluate_model(
                y_train, y_train_pred, y_test, y_test_pred
            )
            
            # Store metadata
            self.metadata = {
                'trained_at': datetime.utcnow().isoformat(),
                'algorithm': 'Linear Regression',
                'training_months': len(X_train),
                'testing_months': len(X_test),
                'total_months': len(monthly_df),
                'train_period': {
                    'start': str(self.train_data['month'].min()),
                    'end': str(self.train_data['month'].max())
                },
                'test_period': {
                    'start': str(self.test_data['month'].min()),
                    'end': str(self.test_data['month'].max())
                },
                'model_coefficients': {
                    'slope': float(self.model.coef_[0]),
                    'intercept': float(self.model.intercept_)
                },
                'metrics': metrics
            }
            
            self.is_trained = True
            
            # Log results
            logger.info("=" * 60)
            logger.info("TRAINING RESULTS")
            logger.info("=" * 60)
            logger.info(f"Train MAE: ₹{metrics['train_mae']:,.2f}")
            logger.info(f"Test MAE: ₹{metrics['test_mae']:,.2f}")
            logger.info(f"Train RMSE: ₹{metrics['train_rmse']:,.2f}")
            logger.info(f"Test RMSE: ₹{metrics['test_rmse']:,.2f}")
            logger.info(f"Train R²: {metrics['train_r2']:.4f}")
            logger.info(f"Test R²: {metrics['test_r2']:.4f}")
            logger.info(f"Model Quality: {metrics['quality']}")
            logger.info("=" * 60)
            
            return {
                'success': True,
                'trained_at': self.metadata['trained_at'],
                'training_months': self.metadata['training_months'],
                'testing_months': self.metadata['testing_months'],
                'metrics': metrics,
                'model_equation': self._get_model_equation()
            }
            
        except Exception as e:
            logger.error(f"Training failed: {str(e)}")
            raise ValueError(f"Model training failed: {str(e)}")
    
    def _evaluate_model(self, y_train: np.ndarray, y_train_pred: np.ndarray,
                       y_test: np.ndarray, y_test_pred: np.ndarray) -> Dict:
        """
        Evaluate model performance using multiple metrics.
        
        Args:
            y_train: Actual training values
            y_train_pred: Predicted training values
            y_test: Actual test values
            y_test_pred: Predicted test values
            
        Returns:
            Dictionary with evaluation metrics
        """
        # Calculate metrics
        train_mae = mean_absolute_error(y_train, y_train_pred)
        test_mae = mean_absolute_error(y_test, y_test_pred)
        
        train_mse = mean_squared_error(y_train, y_train_pred)
        test_mse = mean_squared_error(y_test, y_test_pred)
        
        train_rmse = np.sqrt(train_mse)
        test_rmse = np.sqrt(test_mse)
        
        train_r2 = r2_score(y_train, y_train_pred)
        test_r2 = r2_score(y_test, y_test_pred)
        
        # Calculate percentage errors
        avg_train = np.mean(y_train)
        avg_test = np.mean(y_test)
        
        train_mae_pct = (train_mae / avg_train * 100) if avg_train > 0 else 0
        test_mae_pct = (test_mae / avg_test * 100) if avg_test > 0 else 0
        
        # Determine quality
        if test_r2 > 0.8:
            quality = "Excellent"
            interpretation = "Model explains >80% of variance in expenses"
        elif test_r2 > 0.6:
            quality = "Good"
            interpretation = "Model explains >60% of variance in expenses"
        elif test_r2 > 0.4:
            quality = "Fair"
            interpretation = "Model explains >40% of variance, consider more data"
        else:
            quality = "Poor"
            interpretation = "Model performance is limited, need more historical data or better features"
        
        return {
            'train_mae': round(train_mae, 2),
            'test_mae': round(test_mae, 2),
            'train_mse': round(train_mse, 2),
            'test_mse': round(test_mse, 2),
            'train_rmse': round(train_rmse, 2),
            'test_rmse': round(test_rmse, 2),
            'train_r2': round(train_r2, 4),
            'test_r2': round(test_r2, 4),
            'train_mae_percentage': round(train_mae_pct, 2),
            'test_mae_percentage': round(test_mae_pct, 2),
            'avg_train_expense': round(avg_train, 2),
            'avg_test_expense': round(avg_test, 2),
            'quality': quality,
            'interpretation': interpretation
        }
    
    def _get_model_equation(self) -> str:
        """
        Get human-readable model equation.
        
        Returns:
            String representation of the linear model
        """
        if not self.is_trained:
            return "Model not trained"
        
        slope = self.model.coef_[0]
        intercept = self.model.intercept_
        
        sign = "+" if intercept >= 0 else "-"
        return f"Expense = {slope:.2f} × month_index {sign} {abs(intercept):.2f}"
    
    def predict(self, months_ahead: int = 1, 
                last_month_index: Optional[int] = None) -> Dict:
        """
        Predict future monthly expenses.
        
        Args:
            months_ahead: Number of months to predict (default 1)
            last_month_index: Index of the last historical month 
                            (automatically determined if None)
            
        Returns:
            Dictionary with predictions and confidence intervals
            
        Raises:
            ValueError: If model is not trained or invalid parameters
        """
        if not self.is_trained:
            raise ValueError("Model not trained. Call train() first.")
        
        if months_ahead < 1:
            raise ValueError("months_ahead must be at least 1")
        
        if months_ahead > 12:
            logger.warning(f"Predicting {months_ahead} months ahead may be unreliable")
        
        try:
            # Determine starting index for predictions
            if last_month_index is None:
                if self.test_data is not None and not self.test_data.empty:
                    last_month_index = int(self.test_data['month_index'].max())
                elif self.train_data is not None and not self.train_data.empty:
                    last_month_index = int(self.train_data['month_index'].max())
                elif hasattr(self, 'last_month_index') and self.last_month_index is not None:
                    last_month_index = self.last_month_index
                else:
                    raise ValueError("Cannot determine last month index")
            
            # Create future month indices
            future_indices = np.array([
                [last_month_index + i] for i in range(1, months_ahead + 1)
            ])
            
            # Make predictions
            predictions = self.model.predict(future_indices)
            
            # Apply non-negative constraint (expenses cannot be negative)
            predictions = np.maximum(predictions, 0)
            
            # Calculate confidence intervals using residual standard error
            if self.test_data is not None and not self.test_data.empty:
                y_test = self.test_data['total_amount'].values
                y_test_pred = self.model.predict(self.test_data[['month_index']].values)
                residuals = y_test - y_test_pred
                std_error = np.std(residuals)
            else:
                # Fallback: use 10% of mean prediction as error estimate
                std_error = np.mean(predictions) * 0.1
            
            # 95% confidence interval (±2 standard errors)
            lower_bound = np.maximum(predictions - 2 * std_error, 0)
            upper_bound = predictions + 2 * std_error
            
            # Format results
            predictions_list = []
            for i, pred in enumerate(predictions):
                predictions_list.append({
                    'month_offset': i + 1,
                    'month_index': int(future_indices[i][0]),
                    'predicted_amount': round(float(pred), 2),
                    'lower_bound': round(float(lower_bound[i]), 2),
                    'upper_bound': round(float(upper_bound[i]), 2)
                })
            
            logger.info(f"Generated predictions for {months_ahead} future months")
            
            return {
                'success': True,
                'months_ahead': months_ahead,
                'predictions': predictions_list,
                'confidence_level': 0.95,
                'std_error': round(float(std_error), 2),
                'model_equation': self._get_model_equation(),
                'warning': 'Predictions are estimates based on historical trends and may not account for future changes in spending behavior.' if months_ahead > 3 else None
            }
            
        except Exception as e:
            logger.error(f"Prediction failed: {str(e)}")
            raise ValueError(f"Failed to generate predictions: {str(e)}")
    
    def save_model(self, model_path: str = MODEL_PATH, 
                  metadata_path: str = METADATA_PATH) -> bool:
        """
        Save trained model and metadata to disk.
        
        Args:
            model_path: Path to save model file
            metadata_path: Path to save metadata JSON
            
        Returns:
            True if successful
            
        Raises:
            ValueError: If model is not trained
        """
        if not self.is_trained:
            raise ValueError("Cannot save untrained model")
        
        try:
            # Create models directory if it doesn't exist
            os.makedirs(os.path.dirname(model_path), exist_ok=True)
            
            # Prepare data for saving (store last month index from test data)
            model_data = {
                'model': self.model,
                'metadata': self.metadata,
                'last_month_index': int(self.test_data['month_index'].max()) if self.test_data is not None and not self.test_data.empty else None
            }
            
            # Save model
            joblib.dump(model_data, model_path)
            logger.info(f"Model saved to {model_path}")
            
            # Save metadata
            with open(metadata_path, 'w') as f:
                json.dump(self.metadata, f, indent=2)
            logger.info(f"Metadata saved to {metadata_path}")
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to save model: {str(e)}")
            raise
    
    def load_model(self, model_path: str = MODEL_PATH,
                  metadata_path: str = METADATA_PATH) -> bool:
        """
        Load trained model and metadata from disk.
        
        Args:
            model_path: Path to model file
            metadata_path: Path to metadata JSON
            
        Returns:
            True if successful
            
        Raises:
            FileNotFoundError: If model files don't exist
        """
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model file not found: {model_path}")
        
        if not os.path.exists(metadata_path):
            raise FileNotFoundError(f"Metadata file not found: {metadata_path}")
        
        try:
            # Load model data
            model_data = joblib.load(model_path)
            
            # Handle both old and new save formats
            if isinstance(model_data, dict) and 'model' in model_data:
                self.model = model_data['model']
                self.last_month_index = model_data.get('last_month_index')
            else:
                # Old format: just the model
                self.model = model_data
                self.last_month_index = None
            
            logger.info(f"Model loaded from {model_path}")
            
            # Load metadata
            with open(metadata_path, 'r') as f:
                self.metadata = json.load(f)
            logger.info(f"Metadata loaded from {metadata_path}")
            
            self.is_trained = True
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to load model: {str(e)}")
            raise


def is_model_trained() -> bool:
    """
    Check if a trained predictor model exists.
    
    Returns:
        True if model files exist
    """
    return os.path.exists(MODEL_PATH) and os.path.exists(METADATA_PATH)


def get_model_info() -> Dict:
    """
    Get information about the trained model.
    
    Returns:
        Dictionary with model metadata or None if not trained
    """
    if not is_model_trained():
        return {'is_trained': False, 'message': 'Model not trained yet'}
    
    try:
        with open(METADATA_PATH, 'r') as f:
            metadata = json.load(f)
        
        return {
            'is_trained': True,
            'metadata': metadata
        }
    except Exception as e:
        logger.error(f"Failed to read model info: {str(e)}")
        return {'is_trained': False, 'error': str(e)}


def load_predictor() -> ExpensePredictor:
    """
    Load the trained predictor model.
    
    Returns:
        Loaded ExpensePredictor instance
        
    Raises:
        FileNotFoundError: If model not found
    """
    global _model, _metadata
    
    if _model is None:
        predictor = ExpensePredictor()
        predictor.load_model()
        _model = predictor
        _metadata = predictor.metadata
    
    return _model
