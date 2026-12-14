"""
Income service for managing income transactions.
Handles business logic for income CRUD operations.
"""

from datetime import datetime
from bson import ObjectId
from utils.db_connection import get_collection
import logging

logger = logging.getLogger(__name__)


class IncomeService:
    """Service class for income transactions."""
    
    def __init__(self):
        """Initialize income service."""
        pass
    
    @property
    def collection(self):
        """Get income collection (fresh connection each time)."""
        return get_collection('income')
    
    def create_income(self, data):
        """
        Create a new income transaction.
        
        Args:
            data (dict): Income transaction data
                - title (str): Income title
                - amount (float): Income amount
                - category (str): Income category/source
                - date (str): Transaction date (ISO format)
                - description (str, optional): Additional details
        
        Returns:
            dict: Created income document with _id
            
        Raises:
            ValueError: If validation fails
            Exception: If database operation fails
        """
        # Validate required fields
        self._validate_income_data(data)
        
        # Prepare document
        income_doc = {
            'title': data['title'].strip(),
            'amount': float(data['amount']),
            'category': data['category'].strip(),
            'date': self._parse_date(data['date']),
            'description': data.get('description', '').strip(),
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        
        try:
            # Insert into database
            result = self.collection.insert_one(income_doc)
            income_doc['_id'] = result.inserted_id
            
            logger.info(f"Created income transaction: {result.inserted_id}")
            return self._format_income_document(income_doc)
            
        except Exception as e:
            logger.error(f"Failed to create income: {str(e)}")
            raise Exception(f"Database error: {str(e)}")
    
    def get_all_income(self, filters=None):
        """
        Retrieve all income transactions with optional filters.
        
        Args:
            filters (dict, optional): Query filters
                - start_date (str): Filter by date >= start_date
                - end_date (str): Filter by date <= end_date
                - category (str): Filter by category
        
        Returns:
            list: List of income documents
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
        
        try:
            # Retrieve documents sorted by date (newest first)
            cursor = self.collection.find(query).sort('date', -1)
            income_list = [self._format_income_document(doc) for doc in cursor]
            
            logger.info(f"Retrieved {len(income_list)} income transactions")
            return income_list
            
        except Exception as e:
            logger.error(f"Failed to retrieve income: {str(e)}")
            raise Exception(f"Database error: {str(e)}")
    
    def get_income_by_id(self, income_id):
        """
        Retrieve a specific income transaction by ID.
        
        Args:
            income_id (str): Income document ID
        
        Returns:
            dict: Income document or None if not found
        """
        try:
            doc = self.collection.find_one({'_id': ObjectId(income_id)})
            if doc:
                return self._format_income_document(doc)
            return None
        except Exception as e:
            logger.error(f"Failed to retrieve income {income_id}: {str(e)}")
            return None
    
    def _validate_income_data(self, data):
        """
        Validate income transaction data.
        
        Args:
            data (dict): Income data to validate
            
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
    
    def _format_income_document(self, doc):
        """
        Format income document for API response.
        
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
