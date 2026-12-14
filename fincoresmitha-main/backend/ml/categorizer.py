"""
Expense Categorizer Module using TF-IDF + Multinomial Naive Bayes.

This module provides functionality to train and use a machine learning model
for automatic expense categorization based on expense descriptions.
"""

import os
import json
import logging
from datetime import datetime
import pandas as pd
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Model paths
MODEL_DIR = os.path.join(os.path.dirname(__file__), 'models')
MODEL_PATH = os.path.join(MODEL_DIR, 'expense_categorizer.pkl')
VECTORIZER_PATH = os.path.join(MODEL_DIR, 'expense_vectorizer.pkl')
METADATA_PATH = os.path.join(MODEL_DIR, 'model_metadata.json')

# Global variables for loaded model and vectorizer
_model = None
_vectorizer = None
_metadata = None


def train_categorizer(training_data_path):
    """
    Train the expense categorizer model using TF-IDF + Multinomial Naive Bayes.
    
    Args:
        training_data_path (str): Path to the CSV training data file.
        
    Returns:
        dict: Training results including accuracy, metrics, and metadata.
        
    Raises:
        FileNotFoundError: If training data file doesn't exist.
        ValueError: If CSV format is invalid or data is insufficient.
    """
    logger.info("=" * 60)
    logger.info("TRAINING EXPENSE CATEGORIZER MODEL")
    logger.info("=" * 60)
    
    # Step 1: Load and validate training data
    logger.info(f"Loading training data from: {training_data_path}")
    
    if not os.path.exists(training_data_path):
        raise FileNotFoundError(f"Training data file not found: {training_data_path}")
    
    try:
        df = pd.read_csv(training_data_path)
    except Exception as e:
        raise ValueError(f"Failed to read CSV file: {str(e)}")
    
    # Validate CSV columns
    if 'description' not in df.columns or 'category' not in df.columns:
        raise ValueError("CSV must contain 'description' and 'category' columns")
    
    # Check for empty data
    if len(df) < 10:
        raise ValueError("Insufficient training data. Need at least 10 records.")
    
    # Check for missing values
    if df['description'].isnull().any() or df['category'].isnull().any():
        raise ValueError("Training data contains null values")
    
    logger.info(f"✅ Loaded {len(df)} training records")
    logger.info(f"✅ Categories: {df['category'].unique().tolist()}")
    
    # Step 2: Prepare features and labels
    X = df['description'].values  # Feature: descriptions
    y = df['category'].values      # Labels: categories
    
    logger.info(f"\nCategory distribution:")
    category_counts = df['category'].value_counts().sort_index()
    for cat, count in category_counts.items():
        logger.info(f"  {cat}: {count} records")
    
    # Step 3: Split data with stratification
    logger.info("\n" + "=" * 60)
    logger.info("SPLITTING DATA")
    logger.info("=" * 60)
    
    X_train, X_test, y_train, y_test = train_test_split(
        X, y,
        test_size=0.2,
        random_state=42,
        stratify=y  # Maintain category distribution in train/test
    )
    
    logger.info(f"✅ Training set: {len(X_train)} records")
    logger.info(f"✅ Testing set: {len(X_test)} records")
    
    # Step 4: Create and train TF-IDF Vectorizer
    logger.info("\n" + "=" * 60)
    logger.info("TRAINING TF-IDF VECTORIZER")
    logger.info("=" * 60)
    
    vectorizer = TfidfVectorizer(
        max_features=500,        # Limit vocabulary size
        lowercase=True,          # Convert to lowercase
        stop_words='english',    # Remove common English stop words
        ngram_range=(1, 3),      # Use unigrams, bigrams, and trigrams
        min_df=1,                # Minimum document frequency
        max_df=0.9,              # Maximum document frequency
        sublinear_tf=True        # Apply sublinear tf scaling
    )
    
    X_train_tfidf = vectorizer.fit_transform(X_train)
    X_test_tfidf = vectorizer.transform(X_test)
    
    logger.info(f"✅ Vocabulary size: {len(vectorizer.vocabulary_)}")
    logger.info(f"✅ Training features shape: {X_train_tfidf.shape}")
    logger.info(f"✅ Testing features shape: {X_test_tfidf.shape}")
    
    # Step 5: Train Multinomial Naive Bayes classifier
    logger.info("\n" + "=" * 60)
    logger.info("TRAINING MULTINOMIAL NAIVE BAYES CLASSIFIER")
    logger.info("=" * 60)
    
    model = MultinomialNB(alpha=1.0)  # Laplace smoothing
    model.fit(X_train_tfidf, y_train)
    
    logger.info("✅ Model training completed")
    
    # Step 6: Evaluate model
    logger.info("\n" + "=" * 60)
    logger.info("MODEL EVALUATION")
    logger.info("=" * 60)
    
    # Predictions on training set
    y_train_pred = model.predict(X_train_tfidf)
    train_accuracy = accuracy_score(y_train, y_train_pred)
    
    # Predictions on testing set
    y_test_pred = model.predict(X_test_tfidf)
    test_accuracy = accuracy_score(y_test, y_test_pred)
    
    logger.info(f"✅ Training Accuracy: {train_accuracy:.4f} ({train_accuracy*100:.2f}%)")
    logger.info(f"✅ Testing Accuracy: {test_accuracy:.4f} ({test_accuracy*100:.2f}%)")
    
    # Classification report
    logger.info("\n" + "=" * 60)
    logger.info("CLASSIFICATION REPORT (Test Set)")
    logger.info("=" * 60)
    report = classification_report(y_test, y_test_pred)
    logger.info("\n" + report)
    
    # Confusion matrix
    logger.info("=" * 60)
    logger.info("CONFUSION MATRIX (Test Set)")
    logger.info("=" * 60)
    cm = confusion_matrix(y_test, y_test_pred)
    categories = sorted(df['category'].unique())
    
    # Print confusion matrix with labels
    logger.info("\nPredicted →")
    logger.info("Actual ↓\n")
    header = "".ljust(15) + " ".join([cat[:6].ljust(7) for cat in categories])
    logger.info(header)
    for i, cat in enumerate(categories):
        row = cat[:15].ljust(15) + " ".join([str(cm[i][j]).ljust(7) for j in range(len(categories))])
        logger.info(row)
    
    # Step 7: Save model, vectorizer, and metadata
    logger.info("\n" + "=" * 60)
    logger.info("SAVING MODEL ARTIFACTS")
    logger.info("=" * 60)
    
    # Create models directory if it doesn't exist
    os.makedirs(MODEL_DIR, exist_ok=True)
    
    # Prepare metadata
    metadata = {
        'model_name': 'expense_categorizer',
        'algorithm': 'MultinomialNB + TF-IDF',
        'trained_at': datetime.utcnow().isoformat(),
        'training_records': len(X_train),
        'testing_records': len(X_test),
        'total_records': len(df),
        'train_accuracy': float(train_accuracy),
        'test_accuracy': float(test_accuracy),
        'categories': categories,
        'vocabulary_size': len(vectorizer.vocabulary_),
        'tfidf_params': {
            'max_features': 500,
            'ngram_range': [1, 3],
            'min_df': 1,
            'max_df': 0.9,
            'sublinear_tf': True
        },
        'model_params': {
            'alpha': 1.0
        }
    }
    
    # Save model, vectorizer, and metadata
    save_model(model, vectorizer, metadata)
    
    logger.info("=" * 60)
    logger.info("🎉 MODEL TRAINING COMPLETE!")
    logger.info("=" * 60)
    
    # Return results
    return {
        'success': True,
        'train_accuracy': train_accuracy,
        'test_accuracy': test_accuracy,
        'training_records': len(X_train),
        'testing_records': len(X_test),
        'categories': categories,
        'vocabulary_size': len(vectorizer.vocabulary_),
        'metadata': metadata,
        'classification_report': report
    }


def save_model(model, vectorizer, metadata):
    """
    Save the trained model, vectorizer, and metadata to disk.
    
    Args:
        model: Trained MultinomialNB model.
        vectorizer: Trained TfidfVectorizer.
        metadata (dict): Model metadata and metrics.
        
    Raises:
        Exception: If saving fails.
    """
    try:
        # Save model
        joblib.dump(model, MODEL_PATH)
        logger.info(f"✅ Model saved to: {MODEL_PATH}")
        
        # Save vectorizer
        joblib.dump(vectorizer, VECTORIZER_PATH)
        logger.info(f"✅ Vectorizer saved to: {VECTORIZER_PATH}")
        
        # Save metadata
        with open(METADATA_PATH, 'w') as f:
            json.dump(metadata, f, indent=2)
        logger.info(f"✅ Metadata saved to: {METADATA_PATH}")
        
        # Update global variables
        global _model, _vectorizer, _metadata
        _model = model
        _vectorizer = vectorizer
        _metadata = metadata
        
    except Exception as e:
        logger.error(f"Failed to save model artifacts: {str(e)}")
        raise


def load_model():
    """
    Load the saved model, vectorizer, and metadata from disk.
    
    Returns:
        tuple: (model, vectorizer, metadata)
        
    Raises:
        FileNotFoundError: If model files don't exist.
        Exception: If loading fails.
    """
    global _model, _vectorizer, _metadata
    
    # Return cached model if already loaded
    if _model is not None and _vectorizer is not None:
        logger.debug("Using cached model and vectorizer")
        return _model, _vectorizer, _metadata
    
    logger.info("Loading model artifacts...")
    
    # Check if model files exist
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(f"Model file not found: {MODEL_PATH}")
    
    if not os.path.exists(VECTORIZER_PATH):
        raise FileNotFoundError(f"Vectorizer file not found: {VECTORIZER_PATH}")
    
    if not os.path.exists(METADATA_PATH):
        raise FileNotFoundError(f"Metadata file not found: {METADATA_PATH}")
    
    try:
        # Load model
        _model = joblib.load(MODEL_PATH)
        logger.info(f"✅ Model loaded from: {MODEL_PATH}")
        
        # Load vectorizer
        _vectorizer = joblib.load(VECTORIZER_PATH)
        logger.info(f"✅ Vectorizer loaded from: {VECTORIZER_PATH}")
        
        # Load metadata
        with open(METADATA_PATH, 'r') as f:
            _metadata = json.load(f)
        logger.info(f"✅ Metadata loaded from: {METADATA_PATH}")
        
        logger.info(f"Model trained at: {_metadata.get('trained_at')}")
        logger.info(f"Test accuracy: {_metadata.get('test_accuracy', 0):.4f}")
        
        return _model, _vectorizer, _metadata
        
    except Exception as e:
        logger.error(f"Failed to load model artifacts: {str(e)}")
        raise


def predict_category(description):
    """
    Predict the expense category for a given description.
    
    Args:
        description (str): Expense description text.
        
    Returns:
        dict: Prediction result with category and confidence.
        
    Raises:
        ValueError: If description is invalid.
        FileNotFoundError: If model is not trained yet.
    """
    # Validate input
    if not description or not isinstance(description, str):
        raise ValueError("Description must be a non-empty string")
    
    if not description.strip():
        raise ValueError("Description cannot be empty or only whitespace")
    
    # Load model if not already loaded
    try:
        model, vectorizer, metadata = load_model()
    except FileNotFoundError as e:
        raise FileNotFoundError(
            "Model not found. Please train the model first using train_categorizer()."
        ) from e
    
    # Preprocess and vectorize description
    description_tfidf = vectorizer.transform([description])
    
    # Predict category
    predicted_category = model.predict(description_tfidf)[0]
    
    # Get prediction probabilities
    probabilities = model.predict_proba(description_tfidf)[0]
    
    # Get confidence (probability of predicted class)
    categories = model.classes_
    predicted_index = list(categories).index(predicted_category)
    confidence = probabilities[predicted_index]
    
    # Create result
    result = {
        'description': description,
        'predicted_category': predicted_category,
        'confidence': float(confidence),
        'all_probabilities': {
            cat: float(prob) for cat, prob in zip(categories, probabilities)
        }
    }
    
    logger.debug(f"Prediction: '{description}' → {predicted_category} ({confidence:.2%})")
    
    return result


def get_model_info():
    """
    Get information about the trained model.
    
    Returns:
        dict: Model metadata and status.
    """
    try:
        model, vectorizer, metadata = load_model()
        return {
            'is_trained': True,
            'metadata': metadata
        }
    except FileNotFoundError:
        return {
            'is_trained': False,
            'metadata': None,
            'message': 'Model not trained yet'
        }


def is_model_trained():
    """
    Check if the model has been trained and saved.
    
    Returns:
        bool: True if model exists, False otherwise.
    """
    return (
        os.path.exists(MODEL_PATH) and
        os.path.exists(VECTORIZER_PATH) and
        os.path.exists(METADATA_PATH)
    )


# For module-level testing
if __name__ == "__main__":
    """
    Test the categorizer module.
    """
    print("\n" + "=" * 60)
    print("EXPENSE CATEGORIZER MODULE TEST")
    print("=" * 60)
    
    # Path to training data
    training_data_path = os.path.join(
        os.path.dirname(__file__),
        'training_data',
        'expense_training_data.csv'
    )
    
    # Train the model
    print("\n[1] Training model...")
    try:
        results = train_categorizer(training_data_path)
        print(f"\n✅ Training successful!")
        print(f"Test Accuracy: {results['test_accuracy']:.4f} ({results['test_accuracy']*100:.2f}%)")
    except Exception as e:
        print(f"\n❌ Training failed: {str(e)}")
        exit(1)
    
    # Test predictions
    print("\n" + "=" * 60)
    print("[2] Testing predictions on new descriptions...")
    print("=" * 60)
    
    test_descriptions = [
        "Bought groceries at Target",
        "Paid monthly electric bill",
        "Dinner at Italian restaurant",
        "Took Lyft to downtown",
        "Visited dentist for cleaning",
        "Purchased laptop from Apple Store",
        "Online Python programming course",
        "Concert tickets for rock band",
        "Hotel booking in Paris",
        "Haircut and styling at salon"
    ]
    
    print("\nPredictions:")
    print("-" * 60)
    
    for desc in test_descriptions:
        try:
            result = predict_category(desc)
            print(f"\n📝 Description: {desc}")
            print(f"✅ Predicted: {result['predicted_category']}")
            print(f"📊 Confidence: {result['confidence']:.2%}")
            
            # Show top 3 probabilities
            probs = result['all_probabilities']
            top_3 = sorted(probs.items(), key=lambda x: x[1], reverse=True)[:3]
            print(f"   Top 3: {', '.join([f'{cat}({prob:.1%})' for cat, prob in top_3])}")
            
        except Exception as e:
            print(f"\n❌ Prediction failed for '{desc}': {str(e)}")
    
    # Test model reload
    print("\n" + "=" * 60)
    print("[3] Testing model reload...")
    print("=" * 60)
    
    # Note: In the actual test, we'll reload from disk to verify persistence
    
    try:
        model, vectorizer, metadata = load_model()
        print("✅ Model reloaded successfully")
        print(f"   Trained at: {metadata['trained_at']}")
        print(f"   Accuracy: {metadata['test_accuracy']:.4f}")
        print(f"   Categories: {', '.join(metadata['categories'])}")
    except Exception as e:
        print(f"❌ Model reload failed: {str(e)}")
    
    print("\n" + "=" * 60)
    print("🎉 ALL TESTS COMPLETE!")
    print("=" * 60)
