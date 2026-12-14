"""
API routes for Machine Learning operations.

This module provides Flask API endpoints for:
- Training the expense categorization model
- Predicting expense categories
- Retrieving model status and metadata
"""

from flask import Blueprint, request, jsonify
from services.ml_service import MLService
import logging

logger = logging.getLogger(__name__)

# Create Blueprint
ml_bp = Blueprint('ml', __name__)

# Initialize service
ml_service = MLService()


@ml_bp.route('/train-categorizer', methods=['POST'])
def train_categorizer():
    """
    Train the expense categorization model.
    
    This endpoint:
    - Loads training data from CSV
    - Trains TF-IDF + Multinomial Naive Bayes model
    - Saves model artifacts
    - Stores metadata in MongoDB
    - Returns training results
    
    Request Body:
        None required (uses default training data)
    
    Returns:
        200: Model trained successfully
        500: Training failed
    
    Response Example:
        {
            "message": "Model trained successfully",
            "data": {
                "success": true,
                "train_accuracy": 0.95,
                "test_accuracy": 0.92,
                "training_records": 160,
                "testing_records": 40,
                "total_records": 200,
                "categories": ["Food", "Transportation", ...],
                "vocabulary_size": 150,
                "trained_at": "2024-01-15T10:30:00",
                "algorithm": "MultinomialNB + TF-IDF",
                "model_id": "507f1f77bcf86cd799439011"
            }
        }
    """
    try:
        logger.info("Training categorizer model...")
        
        # Train the model
        result = ml_service.train_expense_categorizer()
        
        if not result.get('success'):
            logger.error("Training failed - no success flag")
            return jsonify({
                'error': 'Training Failed',
                'message': 'Model training did not complete successfully'
            }), 500
        
        logger.info(f"Model trained successfully. Test accuracy: {result['test_accuracy']:.2%}")
        
        return jsonify({
            'message': 'Model trained successfully',
            'data': result
        }), 200
        
    except FileNotFoundError as e:
        logger.error(f"Training data not found: {str(e)}")
        return jsonify({
            'error': 'File Not Found',
            'message': str(e)
        }), 500
        
    except ValueError as e:
        logger.error(f"Invalid training data: {str(e)}")
        return jsonify({
            'error': 'Validation Error',
            'message': str(e)
        }), 500
        
    except Exception as e:
        logger.error(f"Training failed: {str(e)}", exc_info=True)
        return jsonify({
            'error': 'Internal Server Error',
            'message': f'Failed to train model: {str(e)}'
        }), 500


@ml_bp.route('/predict-category', methods=['POST'])
def predict_category():
    """
    Predict the category for an expense description.
    
    This endpoint:
    - Validates input description
    - Loads the trained model
    - Predicts the most likely category
    - Returns prediction with confidence scores
    
    Request Body:
        {
            "description": "Lunch at a restaurant"
        }
    
    Returns:
        200: Prediction successful
        400: Invalid input
        404: Model not trained
        500: Prediction failed
    
    Response Example:
        {
            "message": "Category predicted successfully",
            "data": {
                "description": "Lunch at a restaurant",
                "predicted_category": "Food",
                "confidence": 0.89,
                "all_probabilities": {
                    "Food": 0.89,
                    "Entertainment": 0.06,
                    "Transportation": 0.03,
                    ...
                }
            }
        }
    """
    try:
        # Get request data
        data = request.get_json()
        
        if not data:
            return jsonify({
                'error': 'Bad Request',
                'message': 'Request body is required'
            }), 400
        
        # Extract and validate description
        description = data.get('description')
        
        if not description:
            return jsonify({
                'error': 'Bad Request',
                'message': 'Field "description" is required'
            }), 400
        
        if not isinstance(description, str):
            return jsonify({
                'error': 'Bad Request',
                'message': 'Field "description" must be a string'
            }), 400
        
        if not description.strip():
            return jsonify({
                'error': 'Bad Request',
                'message': 'Field "description" cannot be empty or only whitespace'
            }), 400
        
        # Make prediction
        result = ml_service.predict_expense_category(description)
        
        return jsonify({
            'message': 'Category predicted successfully',
            'data': result
        }), 200
        
    except FileNotFoundError as e:
        logger.warning(f"Model not trained: {str(e)}")
        return jsonify({
            'error': 'Model Not Found',
            'message': 'The expense categorizer model has not been trained yet. Please train the model first using POST /api/ml/train-categorizer'
        }), 404
        
    except ValueError as e:
        logger.warning(f"Invalid input: {str(e)}")
        return jsonify({
            'error': 'Validation Error',
            'message': str(e)
        }), 400
        
    except Exception as e:
        logger.error(f"Prediction failed: {str(e)}", exc_info=True)
        return jsonify({
            'error': 'Internal Server Error',
            'message': f'Failed to predict category: {str(e)}'
        }), 500


@ml_bp.route('/categorizer/status', methods=['GET'])
def get_categorizer_status():
    """
    Get the current status and metadata of the expense categorizer model.
    
    This endpoint returns:
    - Whether the model is trained and available
    - Model metadata (algorithm, accuracy, training date, etc.)
    - Supported categories
    - Training dataset information
    
    Request Body:
        None
    
    Returns:
        200: Status retrieved successfully
        500: Failed to retrieve status
    
    Response Example (trained):
        {
            "message": "Model status retrieved successfully",
            "data": {
                "is_trained": true,
                "model_name": "expense_categorizer",
                "algorithm": "MultinomialNB + TF-IDF",
                "version": "1.0.0",
                "trained_at": "2024-01-15T10:30:00",
                "train_accuracy": 0.95,
                "test_accuracy": 0.92,
                "training_records": 160,
                "testing_records": 40,
                "total_records": 200,
                "categories": ["Food", "Transportation", ...],
                "vocabulary_size": 150,
                "status": "active",
                "mongodb_stored": true
            }
        }
    
    Response Example (not trained):
        {
            "message": "Model status retrieved successfully",
            "data": {
                "is_trained": false,
                "model_name": "expense_categorizer",
                "status": "not_trained",
                "message": "Model has not been trained yet...",
                "mongodb_stored": false
            }
        }
    """
    try:
        # Get model status
        status = ml_service.get_model_status()
        
        return jsonify({
            'message': 'Model status retrieved successfully',
            'data': status
        }), 200
        
    except Exception as e:
        logger.error(f"Failed to get model status: {str(e)}", exc_info=True)
        return jsonify({
            'error': 'Internal Server Error',
            'message': f'Failed to retrieve model status: {str(e)}'
        }), 500
