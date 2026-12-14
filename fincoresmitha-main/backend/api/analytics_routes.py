"""
API routes for Analytics operations.

This module provides Flask API endpoints for:
- Training the expense prediction model
- Generating future expense predictions
- Retrieving model status and metadata
- Retrieving model evaluation metrics
- Retrieving historical spending trends

Phase 4.2: Service Layer & API Integration
"""

from flask import Blueprint, request, jsonify
from services.analytics_service import AnalyticsService
import logging

logger = logging.getLogger(__name__)

# Create Blueprint
analytics_bp = Blueprint('analytics', __name__)

# Initialize service
analytics_service = AnalyticsService()


@analytics_bp.route('/train', methods=['POST'])
def train_prediction_model():
    """
    Train the expense prediction model using real MongoDB data.
    
    This endpoint:
    - Fetches historical expense data from MongoDB
    - Validates data sufficiency (minimum 3 months required)
    - Trains Linear Regression model
    - Saves model artifacts
    - Returns training results and evaluation metrics
    
    Request Body:
        None required (uses all available MongoDB expense data)
        Optional: { "test_size": 0.2 } (default 0.2)
    
    Returns:
        200: Model trained successfully
        400: Insufficient data
        500: Training failed
    
    Response Example:
        {
            "message": "Model trained successfully on 9 months of real expense data",
            "data": {
                "success": true,
                "trained_at": "2026-12-12T10:30:00",
                "training_months": 9,
                "testing_months": 3,
                "total_months": 12,
                "metrics": {
                    "train_mae": 1281.81,
                    "test_mae": 4326.26,
                    "train_rmse": 1445.29,
                    "test_rmse": 5191.85,
                    "train_r2": 0.6755,
                    "test_r2": -2.5347,
                    "quality": "Poor",
                    "interpretation": "..."
                },
                "model_equation": "Expense = 807.65 × month_index + 35312.28",
                "data_source": "mongodb",
                "data_sufficiency": {
                    "sufficient": true,
                    "current_months": 12,
                    "status": "optimal"
                }
            }
        }
    """
    try:
        logger.info("POST /api/analytics/train - Training prediction model")
        
        # Get optional parameters
        data = request.get_json() if request.is_json else {}
        test_size = data.get('test_size', 0.2)
        
        # Validate test_size
        if not isinstance(test_size, (int, float)) or not 0 < test_size < 1:
            return jsonify({
                'error': 'Validation Error',
                'message': 'test_size must be a number between 0 and 1'
            }), 400
        
        # Train the model
        result = analytics_service.train_prediction_model(test_size=test_size)
        
        logger.info(f"Model trained successfully. Test R²: {result['metrics']['test_r2']:.4f}")
        
        return jsonify({
            'message': result['message'],
            'data': result
        }), 200
        
    except ValueError as e:
        # Insufficient data or validation error
        logger.error(f"Validation error: {str(e)}")
        return jsonify({
            'error': 'Validation Error',
            'message': str(e)
        }), 400
        
    except Exception as e:
        logger.error(f"Training failed: {str(e)}", exc_info=True)
        return jsonify({
            'error': 'Internal Server Error',
            'message': f'Failed to train prediction model: {str(e)}'
        }), 500


@analytics_bp.route('/predict', methods=['GET'])
def predict_expenses():
    """
    Generate future monthly expense predictions.
    
    This endpoint:
    - Loads the trained prediction model
    - Validates the forecast horizon
    - Generates predictions with confidence intervals
    - Returns structured forecast data
    
    Query Parameters:
        months_ahead (int): Number of months to predict (1-12, default 1)
    
    Returns:
        200: Predictions generated successfully
        400: Invalid forecast horizon
        404: Model not trained
        500: Prediction failed
    
    Response Example:
        {
            "message": "Generated predictions for next 3 month(s)",
            "data": {
                "success": true,
                "months_ahead": 3,
                "predictions": [
                    {
                        "month_offset": 1,
                        "month_index": 12,
                        "predicted_amount": 45004.05,
                        "lower_bound": 39263.38,
                        "upper_bound": 50744.72
                    },
                    {
                        "month_offset": 2,
                        "month_index": 13,
                        "predicted_amount": 45811.70,
                        "lower_bound": 40071.03,
                        "upper_bound": 51552.37
                    },
                    {
                        "month_offset": 3,
                        "month_index": 14,
                        "predicted_amount": 46619.34,
                        "lower_bound": 40878.67,
                        "upper_bound": 52360.01
                    }
                ],
                "confidence_level": 0.95,
                "std_error": 2870.34,
                "model_equation": "Expense = 807.65 × month_index + 35312.28",
                "warning": null
            }
        }
    """
    try:
        logger.info("GET /api/analytics/predict - Generating expense predictions")
        
        # Get query parameter
        months_ahead = request.args.get('months_ahead', default=1, type=int)
        
        logger.info(f"Forecast horizon: {months_ahead} month(s)")
        
        # Generate predictions
        result = analytics_service.predict_future_expenses(months_ahead=months_ahead)
        
        logger.info(f"Predictions generated for {months_ahead} month(s)")
        
        return jsonify({
            'message': result['message'],
            'data': result
        }), 200
        
    except ValueError as e:
        # Invalid horizon
        logger.error(f"Validation error: {str(e)}")
        return jsonify({
            'error': 'Validation Error',
            'message': str(e)
        }), 400
        
    except FileNotFoundError as e:
        # Model not trained
        logger.error(f"Model not found: {str(e)}")
        return jsonify({
            'error': 'Not Found',
            'message': str(e)
        }), 404
        
    except Exception as e:
        logger.error(f"Prediction failed: {str(e)}", exc_info=True)
        return jsonify({
            'error': 'Internal Server Error',
            'message': f'Failed to generate predictions: {str(e)}'
        }), 500


@analytics_bp.route('/status', methods=['GET'])
def get_model_status():
    """
    Get current status and metadata of the prediction model.
    
    This endpoint:
    - Checks if model is trained
    - Retrieves model metadata
    - Returns training information and status
    
    Query Parameters:
        None
    
    Returns:
        200: Status retrieved successfully
    
    Response Example (Model Trained):
        {
            "message": "Model is trained and ready for predictions",
            "data": {
                "is_trained": true,
                "model_name": "expense_predictor",
                "algorithm": "Linear Regression",
                "trained_at": "2026-12-12T10:30:00",
                "training_months": 9,
                "testing_months": 3,
                "total_months": 12,
                "train_period": {
                    "start": "2026-01",
                    "end": "2026-09"
                },
                "test_period": {
                    "start": "2026-10",
                    "end": "2026-12"
                },
                "model_coefficients": {
                    "slope": 807.65,
                    "intercept": 35312.28
                },
                "metrics": { ... },
                "data_source": "mongodb",
                "status": "trained"
            }
        }
    
    Response Example (Model Not Trained):
        {
            "message": "Prediction model has not been trained yet",
            "data": {
                "is_trained": false,
                "model_name": "expense_predictor",
                "algorithm": "Linear Regression",
                "status": "not_trained",
                "data_source": null
            }
        }
    """
    try:
        logger.info("GET /api/analytics/status - Getting model status")
        
        # Get model status
        result = analytics_service.get_model_status()
        
        message = result.get('message', 'Model status retrieved')
        
        return jsonify({
            'message': message,
            'data': result
        }), 200
        
    except Exception as e:
        logger.error(f"Failed to get status: {str(e)}", exc_info=True)
        return jsonify({
            'error': 'Internal Server Error',
            'message': f'Failed to retrieve model status: {str(e)}'
        }), 500


@analytics_bp.route('/metrics', methods=['GET'])
def get_model_metrics():
    """
    Retrieve the latest model evaluation metrics.
    
    This endpoint:
    - Checks if model is trained
    - Retrieves evaluation metrics (MAE, RMSE, R²)
    - Returns detailed performance information
    
    Query Parameters:
        None
    
    Returns:
        200: Metrics retrieved successfully (or not available if not trained)
    
    Response Example (Metrics Available):
        {
            "message": "Model evaluation metrics retrieved successfully",
            "data": {
                "available": true,
                "metrics": {
                    "train_mae": 1281.81,
                    "test_mae": 4326.26,
                    "train_mse": 2088863.21,
                    "test_mse": 26945524.97,
                    "train_rmse": 1445.29,
                    "test_rmse": 5191.85,
                    "train_r2": 0.6755,
                    "test_r2": -2.5347,
                    "train_mae_percentage": 3.33,
                    "test_mae_percentage": 9.07,
                    "avg_train_expense": 38475.23,
                    "avg_test_expense": 47708.52,
                    "quality": "Poor",
                    "interpretation": "Model performance is limited, need more historical data"
                },
                "trained_at": "2026-12-12T10:30:00",
                "training_months": 9,
                "testing_months": 3
            }
        }
    
    Response Example (No Metrics):
        {
            "message": "Model not trained yet. No metrics available.",
            "data": {
                "available": false,
                "metrics": null
            }
        }
    """
    try:
        logger.info("GET /api/analytics/metrics - Getting model metrics")
        
        # Get model metrics
        result = analytics_service.get_model_metrics()
        
        message = result.get('message', 'Metrics retrieved')
        
        return jsonify({
            'message': message,
            'data': result
        }), 200
        
    except Exception as e:
        logger.error(f"Failed to get metrics: {str(e)}", exc_info=True)
        return jsonify({
            'error': 'Internal Server Error',
            'message': f'Failed to retrieve metrics: {str(e)}'
        }), 500


@analytics_bp.route('/trends', methods=['GET'])
def get_spending_trends():
    """
    Retrieve historical monthly spending trends from MongoDB.
    
    This endpoint:
    - Fetches expense data from MongoDB
    - Aggregates into monthly totals
    - Calculates summary statistics
    - Returns trend data for visualization
    
    Query Parameters:
        start_date (str): Optional start date (YYYY-MM-DD)
        end_date (str): Optional end date (YYYY-MM-DD)
    
    Returns:
        200: Trends retrieved successfully
        500: Retrieval failed
    
    Response Example:
        {
            "message": "Retrieved 12 months of spending data",
            "data": {
                "success": true,
                "monthly_data": [
                    {
                        "month": "2026-01",
                        "total_amount": 38450.25,
                        "transaction_count": 45,
                        "avg_amount": 854.45,
                        "unique_categories": 8
                    },
                    ...
                ],
                "total_months": 12,
                "date_range": {
                    "start": "2026-01",
                    "end": "2026-12"
                },
                "summary": {
                    "avg_monthly_expense": 40835.91,
                    "min_monthly_expense": 34564.38,
                    "max_monthly_expense": 49830.61,
                    "total_expenses": 490030.92,
                    "std_dev": 4955.29
                },
                "data_sufficiency": {
                    "sufficient": true,
                    "current_months": 12,
                    "status": "optimal"
                }
            }
        }
    """
    try:
        logger.info("GET /api/analytics/trends - Getting spending trends")
        
        # Get optional date filters
        start_date_str = request.args.get('start_date')
        end_date_str = request.args.get('end_date')
        
        # Parse dates if provided
        from datetime import datetime
        start_date = datetime.fromisoformat(start_date_str) if start_date_str else None
        end_date = datetime.fromisoformat(end_date_str) if end_date_str else None
        
        # Get spending trends
        result = analytics_service.get_spending_trends(start_date, end_date)
        
        message = result.get('message', f"Retrieved {result['total_months']} months of spending data")
        
        return jsonify({
            'message': message,
            'data': result
        }), 200
        
    except ValueError as e:
        logger.error(f"Invalid date format: {str(e)}")
        return jsonify({
            'error': 'Validation Error',
            'message': f'Invalid date format. Use YYYY-MM-DD format: {str(e)}'
        }), 400
        
    except Exception as e:
        logger.error(f"Failed to get trends: {str(e)}", exc_info=True)
        return jsonify({
            'error': 'Internal Server Error',
            'message': f'Failed to retrieve spending trends: {str(e)}'
        }), 500
