/**
 * Model Training Card Component
 * Handles ML model training with progress indication and results display
 */

import { useState } from 'react';
import Card from '../common/Card';
import Button from '../common/Button';

const ModelTrainingCard = ({ onTrainingComplete }) => {
  const [isTraining, setIsTraining] = useState(false);
  const [trainingResult, setTrainingResult] = useState(null);
  const [error, setError] = useState(null);

  const handleTrain = async () => {
    setIsTraining(true);
    setError(null);
    setTrainingResult(null);

    try {
      // Import the API function dynamically to avoid circular dependencies
      const { trainCategorizer } = await import('../../api/mlApi');
      const result = await trainCategorizer();
      
      setTrainingResult(result.data);
      
      // Notify parent component about successful training
      if (onTrainingComplete) {
        onTrainingComplete(result.data);
      }
    } catch (err) {
      console.error('Training error:', err);
      setError(err.message || 'Failed to train the model. Please try again.');
    } finally {
      setIsTraining(false);
    }
  };

  return (
    <Card title="Model Training" className="h-full">
      <div className="space-y-4">
        <p className="text-sm text-gray-600">
          Train the expense categorization model using the prepared dataset. 
          This process may take 10-30 seconds.
        </p>

        {/* Training Button */}
        <Button
          variant="primary"
          onClick={handleTrain}
          disabled={isTraining}
          className="w-full"
        >
          {isTraining ? (
            <span className="flex items-center justify-center">
              <svg className="animate-spin -ml-1 mr-3 h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
              </svg>
              Training Model...
            </span>
          ) : (
            '🤖 Train Model'
          )}
        </Button>

        {/* Training Progress Message */}
        {isTraining && (
          <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
            <div className="flex items-center">
              <div className="animate-pulse text-blue-600 mr-3">⚙️</div>
              <div>
                <p className="text-sm font-medium text-blue-900">Training in progress...</p>
                <p className="text-xs text-blue-700 mt-1">
                  Loading dataset, training TF-IDF vectorizer, and training classifier
                </p>
              </div>
            </div>
          </div>
        )}

        {/* Error Message */}
        {error && (
          <div className="bg-red-50 border border-red-200 rounded-lg p-4">
            <div className="flex items-start">
              <span className="text-red-600 mr-2">⚠️</span>
              <div>
                <p className="text-sm font-medium text-red-900">Training Failed</p>
                <p className="text-xs text-red-700 mt-1">{error}</p>
              </div>
            </div>
          </div>
        )}

        {/* Success Message with Results */}
        {trainingResult && trainingResult.success && (
          <div className="bg-green-50 border border-green-200 rounded-lg p-4 space-y-3">
            <div className="flex items-center">
              <span className="text-green-600 mr-2">✓</span>
              <p className="text-sm font-medium text-green-900">
                Model Trained Successfully!
              </p>
            </div>

            {/* Training Metrics */}
            <div className="space-y-2 mt-3">
              <MetricRow 
                label="Training Accuracy" 
                value={`${(trainingResult.train_accuracy * 100).toFixed(2)}%`}
                color="blue"
              />
              <MetricRow 
                label="Testing Accuracy" 
                value={`${(trainingResult.test_accuracy * 100).toFixed(2)}%`}
                color="green"
              />
              <MetricRow 
                label="Training Records" 
                value={trainingResult.training_records}
                color="gray"
              />
              <MetricRow 
                label="Testing Records" 
                value={trainingResult.testing_records}
                color="gray"
              />
              {trainingResult.vocabulary_size && (
                <MetricRow 
                  label="Vocabulary Size" 
                  value={trainingResult.vocabulary_size}
                  color="gray"
                />
              )}
            </div>

            {/* Categories */}
            {trainingResult.categories && trainingResult.categories.length > 0 && (
              <div className="mt-3 pt-3 border-t border-green-200">
                <p className="text-xs font-medium text-green-900 mb-2">
                  Categories ({trainingResult.categories.length}):
                </p>
                <div className="flex flex-wrap gap-1">
                  {trainingResult.categories.map((category, index) => (
                    <span 
                      key={index}
                      className="px-2 py-1 bg-green-100 text-green-800 rounded text-xs"
                    >
                      {category}
                    </span>
                  ))}
                </div>
              </div>
            )}

            {/* Algorithm Info */}
            {trainingResult.algorithm && (
              <div className="mt-2 pt-2 border-t border-green-200">
                <p className="text-xs text-green-700">
                  <strong>Algorithm:</strong> {trainingResult.algorithm}
                </p>
              </div>
            )}
          </div>
        )}

        {/* Info Box */}
        <div className="bg-gray-50 border border-gray-200 rounded-lg p-3">
          <p className="text-xs text-gray-600">
            <strong>Note:</strong> Training will overwrite the existing model. 
            The new model will be saved and metadata will be stored in MongoDB.
          </p>
        </div>
      </div>
    </Card>
  );
};

// Helper component for metric rows
const MetricRow = ({ label, value, color = 'gray' }) => {
  const colorClasses = {
    blue: 'text-blue-700',
    green: 'text-green-700',
    gray: 'text-gray-700'
  };

  return (
    <div className="flex justify-between items-center text-xs">
      <span className="text-gray-600">{label}</span>
      <span className={`font-semibold ${colorClasses[color]}`}>{value}</span>
    </div>
  );
};

export default ModelTrainingCard;
