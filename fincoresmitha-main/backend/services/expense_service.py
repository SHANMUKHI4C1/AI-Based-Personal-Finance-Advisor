"""
Expense service for managing expense transactions.
Handles business logic for expense CRUD operations.
"""

from datetime import datetime
from bson import ObjectId
from utils.db_connection import get_collection
import logging

logger = logging.getLogger(__name__)


class ExpenseService:
    """Service class for expense transactions."""
    
    def __init__(self):
        """Initialize expense service."""
        pass
    
    @property
    def collection(self):
        """Get expenses collection (fresh connection each time)."""
        return get_collection('expenses')
    
    def create_expense(self, data):
        """
        Create a new expense transaction.
        
        Args:
            data (dict): Expense transaction data
                - title (str): Expense title
                - amount (float): Expense amount
                - category (str): Expense category
                - date (str): Transaction date (ISO format)
                - description (str, optional): Additional details
        
        Returns:
            dict: Created expense document with _id
            
        Raises:
            ValueError: If validation fails
            Exception: If database operation fails
        """
        # Validate required fields
        self._validate_expense_data(data)
        
        # Prepare document
        expense_doc = {
            'title': data['title'].strip(),
            'amount': float(data['amount']),
            'category': data['category'].strip(),
            'date': self._parse_date(data['date']),
            'description': data.get('description', '').strip(),
            'is_anomaly': False,  # Will be set by ML model later
            'predicted_category': None,  # Will be set by ML model later
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        
        try:
            # Insert into database
            result = self.collection.insert_one(expense_doc)
            expense_doc['_id'] = result.inserted_id
            
            logger.info(f"Created expense transaction: {result.inserted_id}")
            return self._format_expense_document(expense_doc)
            
        except Exception as e:
            logger.error(f"Failed to create expense: {str(e)}")
            raise Exception(f"Database error: {str(e)}")
    
    def get_all_expenses(self, filters=None):
        """
        Retrieve all expense transactions with optional filters.
        
        Args:
            filters (dict, optional): Query filters
                - start_date (str): Filter by date >= start_date
                - end_date (str): Filter by date <= end_date
                - category (str): Filter by category
                - is_anomaly (bool): Filter anomalies
        
        Returns:
            list: List of expense documents
        """
        query = {}
        
        # Apply filters if provided
        if filters:
            if 'start_date' in filters or 'end_date' in filters:
                query['date'] = {}
                if 'start_date' in filters:
                    query['date']['$gte'] = self._parse_date(filters['start_date'])
                if 'end_date' in filters:
                    query['date']['$lte'] = self._parse_date(filters['end_date'])
            
            if 'category' in filters and filters['category']:
                query['category'] = filters['category'].strip()
            
            if 'is_anomaly' in filters:
                query['is_anomaly'] = filters['is_anomaly']
        
        try:
            # Retrieve documents sorted by date (newest first)
            cursor = self.collection.find(query).sort('date', -1)
            expense_list = [self._format_expense_document(doc) for doc in cursor]
            
            logger.info(f"Retrieved {len(expense_list)} expense transactions")
            return expense_list
            
        except Exception as e:
            logger.error(f"Failed to retrieve expenses: {str(e)}")
            raise Exception(f"Database error: {str(e)}")
    
    def get_expense_by_id(self, expense_id):
        """
        Retrieve a specific expense transaction by ID.
        
        Args:
            expense_id (str): Expense document ID
        
        Returns:
            dict: Expense document or None if not found
        """
        try:
            doc = self.collection.find_one({'_id': ObjectId(expense_id)})
            if doc:
                return self._format_expense_document(doc)
            return None
        except Exception as e:
            logger.error(f"Failed to retrieve expense {expense_id}: {str(e)}")
            return None
    
    def _validate_expense_data(self, data):
        """
        Validate expense transaction data.
        
        Args:
            data (dict): Expense data to validate
            
        Raises:
            ValueError: If validation fails
        """
        # Check required fields
        required_fields = ['title', 'amount', 'category', 'date']
        for field in required_fields:
            if field not in data or not data[field]:
                raise ValueError(f"Missing required field: {field}")
        
        # Validate title
        if not data['title'].strip():
            raise ValueError("Title cannot be empty")
        
        # Validate amount
        try:
            amount = float(data['amount'])
            if amount <= 0:
                raise ValueError("Amount must be a positive number")
        except (ValueError, TypeError):
            raise ValueError("Amount must be a valid positive number")
        
        # Validate category
        if not data['category'].strip():
            raise ValueError("Category cannot be empty")
        
        # Validate date
        try:
            self._parse_date(data['date'])
        except Exception:
            raise ValueError("Invalid date format. Use ISO format (YYYY-MM-DD)")
    
    def _parse_date(self, date_str):
        """
        Parse date string to datetime object.
        
        Args:
            date_str (str): Date string in ISO format
            
        Returns:
            datetime: Parsed datetime object
            
        Raises:
            ValueError: If date format is invalid
        """
        try:
            # Handle ISO format with time
            if 'T' in date_str:
                return datetime.fromisoformat(date_str.replace('Z', '+00:00'))
            # Handle date-only format
            return datetime.strptime(date_str, '%Y-%m-%d')
        except Exception as e:
            raise ValueError(f"Invalid date format: {str(e)}")
    
    def _format_expense_document(self, doc):
        """
        Format expense document for API response.
        
        Args:
            doc (dict): Raw MongoDB document
            
        Returns:
            dict: Formatted document with string _id
        """
        if doc:
            doc['_id'] = str(doc['_id'])
            # Convert datetime objects to ISO format strings
            if 'date' in doc and isinstance(doc['date'], datetime):
                doc['date'] = doc['date'].isoformat()
            if 'created_at' in doc and isinstance(doc['created_at'], datetime):
                doc['created_at'] = doc['created_at'].isoformat()
            if 'updated_at' in doc and isinstance(doc['updated_at'], datetime):
                doc['updated_at'] = doc['updated_at'].isoformat()
        return doc
