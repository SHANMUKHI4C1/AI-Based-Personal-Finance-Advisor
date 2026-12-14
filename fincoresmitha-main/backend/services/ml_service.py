"""
Machine Learning Service Layer for FinCore Analytics.

This service wraps the ML categorizer module and provides:
- Model training orchestration
- Expense category prediction
- Model status and metadata management
- MongoDB integration for model metadata storage
"""

import os
import logging
from datetime import datetime
from bson import ObjectId
from utils.db_connection import get_collection
from ml.categorizer import (
    train_categorizer,
    predict_category,
    load_model,
    get_model_info,
    is_model_trained
)

logger = logging.getLogger(__name__)


class MLService:
    """Service class for ML operations."""
    
    def __init__(self):
        """Initialize ML service."""
        pass
    
    @property
    def collection(self):
        """Get ml_models collection (fresh connection each time)."""
        return get_collection('ml_models')
    
    def train_expense_categorizer(self):
        """
        Train the expense categorization model.
        
        This function:
        1. Loads training data from CSV
        2. Trains TF-IDF + Multinomial Naive Bayes model
        3. Saves model artifacts (model, vectorizer, metadata)
        4. Stores metadata in MongoDB
        5. Returns training results
        
        Returns:
            dict: Training results including:
                - success (bool): Whether training succeeded
                - train_accuracy (float): Training set accuracy
                - test_accuracy (float): Test set accuracy
                - training_records (int): Number of training samples
                - testing_records (int): Number of test samples
                - categories (list): List of category names
                - vocabulary_size (int): TF-IDF vocabulary size
                - trained_at (str): ISO timestamp
                - model_id (str): MongoDB document ID
        
        Raises:
            FileNotFoundError: If training data file not found
            ValueError: If training data is invalid
            Exception: If training or MongoDB storage fails
        """
        logger.info("=" * 60)
        logger.info("ML SERVICE: TRAINING EXPENSE CATEGORIZER")
        logger.info("=" * 60)
        
        try:
            # Get training data path
            training_data_path = os.path.join(
                os.path.dirname(os.path.dirname(__file__)),
                'ml',
                'training_data',
                'expense_training_data.csv'
            )
            
            logger.info(f"Training data path: {training_data_path}")
            
            # Train model using categorizer module
            logger.info("Calling categorizer.train_categorizer()...")
            results = train_categorizer(training_data_path)
            
            if not results.get('success'):
                raise Exception("Training failed - no success flag in results")
            
            logger.info(f"Training completed successfully")
            logger.info(f"Train accuracy: {results['train_accuracy']:.4f}")
            logger.info(f"Test accuracy: {results['test_accuracy']:.4f}")
            
            # Prepare metadata for MongoDB
            metadata = results.get('metadata', {})
            
            # Create MongoDB document
            ml_model_doc = {
                'model_name': 'expense_categorizer',
                'algorithm': metadata.get('algorithm', 'MultinomialNB + TF-IDF'),
                'version': '1.0.0',
                'trained_at': metadata.get('trained_at', datetime.utcnow().isoformat()),
                'training_records': results['training_records'],
                'testing_records': results['testing_records'],
                'total_records': metadata.get('total_records', 
                                             results['training_records'] + results['testing_records']),
                'train_accuracy': results['train_accuracy'],
                'test_accuracy': results['test_accuracy'],
                'categories': results['categories'],
                'vocabulary_size': results['vocabulary_size'],
                'tfidf_params': metadata.get('tfidf_params', {}),
                'model_params': metadata.get('model_params', {}),
                'model_file_path': 'ml/models/expense_categorizer.pkl',
                'vectorizer_file_path': 'ml/models/expense_vectorizer.pkl',
                'metadata_file_path': 'ml/models/model_metadata.json',
                'status': 'active',
                'updated_at': datetime.utcnow()
            }
            
            # Store or update in MongoDB
            try:
                # Use upsert to update if exists, insert if not
                result = self.collection.update_one(
                    {'model_name': 'expense_categorizer'},
                    {'$set': ml_model_doc},
                    upsert=True
                )
                
                if result.upserted_id:
                    model_id = str(result.upserted_id)
                    logger.info(f"Inserted new model metadata with ID: {model_id}")
                else:
                    # Find the document to get its ID
                    doc = self.collection.find_one({'model_name': 'expense_categorizer'})
                    model_id = str(doc['_id']) if doc else None
                    logger.info(f"Updated existing model metadata with ID: {model_id}")
                
            except Exception as e:
                logger.warning(f"Failed to store metadata in MongoDB: {str(e)}")
                logger.warning("Training was successful but metadata not stored in database")
                model_id = None
            
            # Return comprehensive results
            return {
                'success': True,
                'train_accuracy': results['train_accuracy'],
                'test_accuracy': results['test_accuracy'],
                'training_records': results['training_records'],
                'testing_records': results['testing_records'],
                'total_records': metadata.get('total_records'),
                'categories': results['categories'],
                'vocabulary_size': results['vocabulary_size'],
                'trained_at': metadata.get('trained_at'),
                'algorithm': metadata.get('algorithm'),
                'model_id': model_id,
                'classification_report': results.get('classification_report', 'Not available')
            }
            
        except FileNotFoundError as e:
            logger.error(f"Training data file not found: {str(e)}")
            raise FileNotFoundError(
                "Training data file not found. Please ensure "
                "ml/training_data/expense_training_data.csv exists."
            ) from e
        
        except ValueError as e:
            logger.error(f"Invalid training data: {str(e)}")
            raise ValueError(f"Training data validation failed: {str(e)}") from e
        
        except Exception as e:
            logger.error(f"Training failed: {str(e)}")
            raise Exception(f"Model training failed: {str(e)}") from e
    
    def predict_expense_category(self, description):
        """
        Predict the category for an expense description.
        
        Args:
            description (str): Expense description text
        
        Returns:
            dict: Prediction result including:
                - description (str): Input description
                - predicted_category (str): Predicted category name
                - confidence (float): Confidence score (0-1)
                - all_probabilities (dict): Probabilities for all categories
        
        Raises:
            ValueError: If description is invalid
            FileNotFoundError: If model not trained yet
            Exception: If prediction fails
        """
        logger.info("ML SERVICE: PREDICTING EXPENSE CATEGORY")
        logger.debug(f"Input description: {description}")
        
        try:
            # Validate input
            if not description or not isinstance(description, str):
                raise ValueError("Description must be a non-empty string")
            
            if not description.strip():
                raise ValueError("Description cannot be empty or only whitespace")
            
            # Check if model is trained
            if not is_model_trained():
                raise FileNotFoundError(
                    "Model not trained yet. Please train the model first using "
                    "train_expense_categorizer() before making predictions."
                )
            
            # Get prediction from categorizer
            result = predict_category(description)
            
            logger.info(f"Predicted category: {result['predicted_category']} "
                       f"(confidence: {result['confidence']:.2%})")
            
            return result
            
        except ValueError as e:
            logger.error(f"Invalid input: {str(e)}")
            raise
        
        except FileNotFoundError as e:
            logger.error(f"Model not found: {str(e)}")
            raise
        
        except Exception as e:
            logger.error(f"Prediction failed: {str(e)}")
            raise Exception(f"Category prediction failed: {str(e)}") from e
    
    def get_model_status(self):
        """
        Get current status and metadata of the expense categorizer model.
        
        Returns:
            dict: Model status including:
                - is_trained (bool): Whether model is trained and available
                - model_name (str): Model identifier
                - algorithm (str): Algorithm name
                - trained_at (str): Training timestamp (ISO format)
                - train_accuracy (float): Training accuracy
                - test_accuracy (float): Test accuracy
                - training_records (int): Number of training samples
                - testing_records (int): Number of test samples
                - categories (list): Supported categories
                - vocabulary_size (int): TF-IDF vocabulary size
                - version (str): Model version
                - status (str): Model status ('active', 'training', 'inactive')
                - mongodb_stored (bool): Whether metadata is in MongoDB
        """
        logger.info("ML SERVICE: GETTING MODEL STATUS")
        
        # Check if model files exist
        trained = is_model_trained()
        
        if not trained:
            return {
                'is_trained': False,
                'model_name': 'expense_categorizer',
                'status': 'not_trained',
                'message': 'Model has not been trained yet. Call train_expense_categorizer() to train.',
                'mongodb_stored': False
            }
        
        try:
            # Get model info from categorizer module
            model_info = get_model_info()
            metadata = model_info.get('metadata', {})
            
            # Try to get additional info from MongoDB
            mongodb_stored = False
            mongodb_doc = None
            
            try:
                mongodb_doc = self.collection.find_one({'model_name': 'expense_categorizer'})
                if mongodb_doc:
                    mongodb_stored = True
                    logger.debug("Found model metadata in MongoDB")
            except Exception as e:
                logger.warning(f"Could not retrieve MongoDB metadata: {str(e)}")
            
            # Build comprehensive status response
            status = {
                'is_trained': True,
                'model_name': 'expense_categorizer',
                'algorithm': metadata.get('algorithm', 'MultinomialNB + TF-IDF'),
                'version': mongodb_doc.get('version', '1.0.0') if mongodb_doc else '1.0.0',
                'trained_at': metadata.get('trained_at'),
                'train_accuracy': metadata.get('train_accuracy'),
                'test_accuracy': metadata.get('test_accuracy'),
                'training_records': metadata.get('training_records'),
                'testing_records': metadata.get('testing_records'),
                'total_records': metadata.get('total_records'),
                'categories': metadata.get('categories', []),
                'vocabulary_size': metadata.get('vocabulary_size'),
                'tfidf_params': metadata.get('tfidf_params', {}),
                'model_params': metadata.get('model_params', {}),
                'status': mongodb_doc.get('status', 'active') if mongodb_doc else 'active',
                'mongodb_stored': mongodb_stored,
                'model_file_path': 'ml/models/expense_categorizer.pkl',
                'vectorizer_file_path': 'ml/models/expense_vectorizer.pkl'
            }
            
            if mongodb_doc:
                status['model_id'] = str(mongodb_doc['_id'])
                status['updated_at'] = mongodb_doc.get('updated_at')
            
            return status
            
        except Exception as e:
            logger.error(f"Failed to get model status: {str(e)}")
            return {
                'is_trained': trained,
                'model_name': 'expense_categorizer',
                'status': 'error',
                'error': str(e),
                'mongodb_stored': False
            }
    
    def get_model_metadata_from_db(self):
        """
        Retrieve model metadata from MongoDB.
        
        Returns:
            dict: Model metadata document or None if not found
        """
        try:
            doc = self.collection.find_one({'model_name': 'expense_categorizer'})
            if doc:
                doc['_id'] = str(doc['_id'])
                if 'updated_at' in doc:
                    doc['updated_at'] = doc['updated_at'].isoformat()
            return doc
        except Exception as e:
            logger.error(f"Failed to retrieve model metadata from MongoDB: {str(e)}")
            return None
    
    def delete_model_metadata(self):
        """
        Delete model metadata from MongoDB (for cleanup/testing).
        
        Returns:
            bool: True if deleted, False otherwise
        """
        try:
            result = self.collection.delete_one({'model_name': 'expense_categorizer'})
            if result.deleted_count > 0:
                logger.info("Deleted model metadata from MongoDB")
                return True
            return False
        except Exception as e:
            logger.error(f"Failed to delete model metadata: {str(e)}")
            return False
