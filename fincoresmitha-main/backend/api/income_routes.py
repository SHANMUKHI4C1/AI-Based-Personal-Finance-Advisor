"""
API routes for income transaction management.
"""

from flask import Blueprint, request, jsonify
from services.income_service import IncomeService
import logging

logger = logging.getLogger(__name__)

# Create Blueprint
income_bp = Blueprint('income', __name__)

# Initialize service
income_service = IncomeService()


@income_bp.route('', methods=['POST'])
def create_income():
    """
    Create a new income transaction.
    
    Request Body:
        {
            "title": "Salary",
            "amount": 5000.00,
            "category": "Employment",
            "date": "2024-01-15",
            "description": "Monthly salary" (optional)
        }
    
    Returns:
        201: Income created successfully
        400: Validation error
        500: Server error
    """
    try:
        # Get request data
        data = request.get_json()
        
        if not data:
            return jsonify({
                'error': 'Bad Request',
                'message': 'Request body is required'
            }), 400
        
        # Create income
        income = income_service.create_income(data)
        
        return jsonify({
            'message': 'Income created successfully',
            'data': income
        }), 201
        
    except ValueError as e:
        logger.warning(f"Validation error: {str(e)}")
        return jsonify({
            'error': 'Validation Error',
            'message': str(e)
        }), 400
        
    except Exception as e:
        logger.error(f"Error creating income: {str(e)}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Failed to create income transaction'
        }), 500


@income_bp.route('', methods=['GET'])
def get_all_income():
    """
    Retrieve all income transactions with optional filters.
    
    Query Parameters:
        - start_date: Filter by date >= start_date (YYYY-MM-DD)
        - end_date: Filter by date <= end_date (YYYY-MM-DD)
        - category: Filter by category
    
    Returns:
        200: List of income transactions
        500: Server error
    """
    try:
        # Get query parameters
        filters = {}
        
        if request.args.get('start_date'):
            filters['start_date'] = request.args.get('start_date')
        
        if request.args.get('end_date'):
            filters['end_date'] = request.args.get('end_date')
        
        if request.args.get('category'):
            filters['category'] = request.args.get('category')
        
        # Retrieve income
        income_list = income_service.get_all_income(filters if filters else None)
        
        return jsonify({
            'message': 'Income retrieved successfully',
            'count': len(income_list),
            'data': income_list
        }), 200
        
    except Exception as e:
        logger.error(f"Error retrieving income: {str(e)}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Failed to retrieve income transactions'
        }), 500


@income_bp.route('/<income_id>', methods=['GET'])
def get_income_by_id(income_id):
    """
    Retrieve a specific income transaction by ID.
    
    Path Parameters:
        income_id: Income document ID
    
    Returns:
        200: Income document
        404: Income not found
        500: Server error
    """
    try:
        income = income_service.get_income_by_id(income_id)
        
        if not income:
            return jsonify({
                'error': 'Not Found',
                'message': f'Income with ID {income_id} not found'
            }), 404
        
        return jsonify({
            'message': 'Income retrieved successfully',
            'data': income
        }), 200
        
    except Exception as e:
        logger.error(f"Error retrieving income {income_id}: {str(e)}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Failed to retrieve income transaction'
        }), 500
