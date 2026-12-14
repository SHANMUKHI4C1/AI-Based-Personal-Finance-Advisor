/**
 * Category Prediction Panel Component
 * Allows users to predict expense categories from descriptions
 */

import { useState } from 'react';
import Card from '../common/Card';
import Button from '../common/Button';

const CategoryPredictionPanel = ({ isModelTrained }) => {
  const [description, setDescription] = useState('');
  const [isPredicting, setIsPredicting] = useState(false);
  const [prediction, setPrediction] = useState(null);
  const [error, setError] = useState(null);

  const handlePredict = async (e) => {
    e.preventDefault();
    
    // Validation
    if (!description.trim()) {
      setError('Please enter an expense description');
      return;
    }

    setIsPredicting(true);
    setError(null);
    setPrediction(null);

    try {
      // Import the API function dynamically
      const { predictCategory } = await import('../../api/mlApi');
      const result = await predictCategory(description);
      
      setPrediction(result.data);
    } catch (err) {
      console.error('Prediction error:', err);
      
      if (err.error === 'Model Not Found') {
        setError('Model not trained yet. Please train the model first.');
      } else {
        setError(err.message || 'Failed to predict category. Please try again.');
      }
    } finally {
      setIsPredicting(false);
    }
  };

  const handleClear = () => {
    setDescription('');
    setPrediction(null);
    setError(null);
  };

  // Sample descriptions for quick testing
  const sampleDescriptions = [
    'Lunch at McDonald\'s',
    'Uber ride to airport',
    'Electric bill payment',
    'Movie tickets',
    'Grocery shopping at supermarket'
  ];

  const handleSampleClick = (sample) => {
    setDescription(sample);
    setPrediction(null);
    setError(null);
  };

  return (
    <Card title="Category Prediction" className="h-full">
      <div className="space-y-4">
        <p className="text-sm text-gray-600">
          Enter an expense description to predict its category using the trained ML model.
        </p>

        {/* Model Status Warning */}
        {!isModelTrained && (
          <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-3">
            <div className="flex items-start">
              <span className="text-yellow-600 mr-2">⚠️</span>
              <p className="text-sm text-yellow-800">
                The model is not trained yet. Please train the model first to enable predictions.
              </p>
            </div>
          </div>
        )}

        {/* Prediction Form */}
        <form onSubmit={handlePredict} className="space-y-4">
          <div>
            <label htmlFor="description" className="block text-sm font-medium text-gray-700 mb-2">
              Expense Description
            </label>
            <textarea
              id="description"
              rows="3"
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              placeholder="e.g., Dinner at Italian restaurant"
              disabled={!isModelTrained || isPredicting}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent disabled:bg-gray-100 disabled:cursor-not-allowed resize-none"
            />
          </div>

          <div className="flex gap-2">
            <Button
              type="submit"
              variant="primary"
              disabled={!isModelTrained || isPredicting || !description.trim()}
              className="flex-1"
            >
              {isPredicting ? (
                <span className="flex items-center justify-center">
                  <svg className="animate-spin -ml-1 mr-2 h-4 w-4 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                    <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                    <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                  </svg>
                  Predicting...
                </span>
              ) : (
                '🔮 Predict Category'
              )}
            </Button>
            
            {(description || prediction || error) && (
              <Button
                type="button"
                variant="secondary"
                onClick={handleClear}
                disabled={isPredicting}
              >
                Clear
              </Button>
            )}
          </div>
        </form>

        {/* Sample Descriptions */}
        {isModelTrained && !prediction && !error && (
          <div>
            <p className="text-xs font-medium text-gray-700 mb-2">Quick Test Samples:</p>
            <div className="flex flex-wrap gap-2">
              {sampleDescriptions.map((sample, index) => (
                <button
                  key={index}
                  onClick={() => handleSampleClick(sample)}
                  className="px-3 py-1 text-xs bg-gray-100 hover:bg-gray-200 text-gray-700 rounded-full transition-colors"
                  disabled={isPredicting}
                >
                  {sample}
                </button>
              ))}
            </div>
          </div>
        )}

        {/* Error Message */}
        {error && (
          <div className="bg-red-50 border border-red-200 rounded-lg p-4">
            <div className="flex items-start">
              <span className="text-red-600 mr-2">⚠️</span>
              <div>
                <p className="text-sm font-medium text-red-900">Prediction Failed</p>
                <p className="text-xs text-red-700 mt-1">{error}</p>
              </div>
            </div>
          </div>
        )}

        {/* Prediction Result */}
        {prediction && (
          <div className="bg-gradient-to-r from-blue-50 to-purple-50 border border-blue-200 rounded-lg p-4 space-y-3">
            <div className="flex items-center justify-between">
              <span className="text-sm font-medium text-gray-700">Predicted Category</span>
              <span className="px-4 py-2 bg-blue-600 text-white rounded-full text-lg font-bold">
                {prediction.predicted_category}
              </span>
            </div>

            {/* Confidence Score */}
            {prediction.confidence !== undefined && (
              <div>
                <div className="flex justify-between items-center mb-2">
                  <span className="text-xs font-medium text-gray-600">Confidence</span>
                  <span className="text-sm font-bold text-blue-700">
                    {(prediction.confidence * 100).toFixed(2)}%
                  </span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2.5">
                  <div 
                    className="bg-gradient-to-r from-blue-500 to-purple-500 h-2.5 rounded-full transition-all duration-500"
                    style={{ width: `${prediction.confidence * 100}%` }}
                  ></div>
                </div>
              </div>
            )}

            {/* All Probabilities */}
            {prediction.all_probabilities && (
              <div className="mt-3 pt-3 border-t border-blue-200">
                <p className="text-xs font-medium text-gray-700 mb-2">
                  All Category Probabilities:
                </p>
                <div className="space-y-1 max-h-48 overflow-y-auto">
                  {Object.entries(prediction.all_probabilities)
                    .sort(([, a], [, b]) => b - a)
                    .map(([category, probability], index) => (
                      <div key={index} className="flex justify-between items-center text-xs">
                        <span className="text-gray-600">{category}</span>
                        <div className="flex items-center gap-2">
                          <div className="w-24 bg-gray-200 rounded-full h-1.5">
                            <div 
                              className="bg-blue-500 h-1.5 rounded-full"
                              style={{ width: `${probability * 100}%` }}
                            ></div>
                          </div>
                          <span className="font-medium text-gray-700 w-12 text-right">
                            {(probability * 100).toFixed(1)}%
                          </span>
                        </div>
                      </div>
                    ))
                  }
                </div>
              </div>
            )}

            {/* Input Description */}
            <div className="mt-3 pt-3 border-t border-blue-200">
              <p className="text-xs text-gray-600">
                <strong>Input:</strong> {prediction.description}
              </p>
            </div>
          </div>
        )}

        {/* Info Box */}
        <div className="bg-gray-50 border border-gray-200 rounded-lg p-3">
          <p className="text-xs text-gray-600">
            <strong>How it works:</strong> The ML model analyzes the description text 
            using TF-IDF vectorization and predicts the most likely expense category 
            using a Multinomial Naive Bayes classifier.
          </p>
        </div>
      </div>
    </Card>
  );
};

export default CategoryPredictionPanel;
