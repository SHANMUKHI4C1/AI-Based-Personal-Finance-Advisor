"""
API routes for expense transaction management.
"""

from flask import Blueprint, request, jsonify
from services.expense_service import ExpenseService
import logging

logger = logging.getLogger(__name__)

# Create Blueprint
expense_bp = Blueprint('expenses', __name__)

# Initialize service
expense_service = ExpenseService()


@expense_bp.route('', methods=['POST'])
def create_expense():
    """
    Create a new expense transaction.
    
    Request Body:
        {
            "title": "Grocery Shopping",
            "amount": 150.50,
            "category": "Food",
            "date": "2024-01-15",
            "description": "Weekly groceries" (optional)
        }
    
    Returns:
        201: Expense created successfully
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
        
        # Create expense
        expense = expense_service.create_expense(data)
        
        return jsonify({
            'message': 'Expense created successfully',
            'data': expense
        }), 201
        
    except ValueError as e:
        logger.warning(f"Validation error: {str(e)}")
        return jsonify({
            'error': 'Validation Error',
            'message': str(e)
        }), 400
        
    except Exception as e:
        logger.error(f"Error creating expense: {str(e)}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Failed to create expense transaction'
        }), 500


@expense_bp.route('', methods=['GET'])
def get_all_expenses():
    """
    Retrieve all expense transactions with optional filters.
    
    Query Parameters:
        - start_date: Filter by date >= start_date (YYYY-MM-DD)
        - end_date: Filter by date <= end_date (YYYY-MM-DD)
        - category: Filter by category
        - is_anomaly: Filter anomalies (true/false)
    
    Returns:
        200: List of expense transactions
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
        
        if request.args.get('is_anomaly'):
            filters['is_anomaly'] = request.args.get('is_anomaly').lower() == 'true'
        
        # Retrieve expenses
        expense_list = expense_service.get_all_expenses(filters if filters else None)
        
        return jsonify({
            'message': 'Expenses retrieved successfully',
            'count': len(expense_list),
            'data': expense_list
        }), 200
        
    except Exception as e:
        logger.error(f"Error retrieving expenses: {str(e)}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Failed to retrieve expense transactions'
        }), 500


@expense_bp.route('/<expense_id>', methods=['GET'])
def get_expense_by_id(expense_id):
    """
    Retrieve a specific expense transaction by ID.
    
    Path Parameters:
        expense_id: Expense document ID
    
    Returns:
        200: Expense document
        404: Expense not found
        500: Server error
    """
    try:
        expense = expense_service.get_expense_by_id(expense_id)
        
        if not expense:
            return jsonify({
                'error': 'Not Found',
                'message': f'Expense with ID {expense_id} not found'
            }), 404
        
        return jsonify({
            'message': 'Expense retrieved successfully',
            'data': expense
        }), 200
        
    except Exception as e:
        logger.error(f"Error retrieving expense {expense_id}: {str(e)}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'Failed to retrieve expense transaction'
        }), 500
