/**
 * ML Insights Dashboard Page
 * Main page for machine learning features including model training,
 * category prediction, and model status monitoring
 */

import { useState, useEffect } from 'react';
import { getModelStatus } from '../api/mlApi';
import ModelStatusDisplay from '../components/ml/ModelStatusDisplay';
import ModelTrainingCard from '../components/ml/ModelTrainingCard';
import CategoryPredictionPanel from '../components/ml/CategoryPredictionPanel';
import Alert from '../components/common/Alert';

const MLInsightsPage = () => {
  const [modelStatus, setModelStatus] = useState(null);
  const [loading, setLoading] = useState(true);
  const [alert, setAlert] = useState({ type: '', message: '' });

  useEffect(() => {
    fetchModelStatus();
  }, []);

  const fetchModelStatus = async () => {
    try {
      setLoading(true);
      const response = await getModelStatus();
      setModelStatus(response.data);
    } catch (error) {
      console.error('Failed to fetch model status:', error);
      showAlert('error', error.message || 'Failed to load model status');
    } finally {
      setLoading(false);
    }
  };

  const handleTrainingComplete = (trainingData) => {
    showAlert('success', 'Model trained successfully!');
    // Refresh model status after training
    setTimeout(() => {
      fetchModelStatus();
    }, 1000);
  };

  const showAlert = (type, message) => {
    setAlert({ type, message });
    setTimeout(() => setAlert({ type: '', message: '' }), 5000);
  };

  const isModelTrained = modelStatus?.is_trained || false;

  return (
    <div className="min-h-screen bg-gradient-to-br from-purple-50 via-blue-50 to-indigo-100 p-4 md:p-8">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="mb-6">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-gray-900 mb-2 flex items-center">
                🤖 ML Insights Dashboard
              </h1>
              <p className="text-gray-600">
                Train models, predict expense categories, and monitor ML performance
              </p>
            </div>
            <a
              href="/"
              className="px-4 py-2 text-sm font-medium text-gray-700 bg-white rounded-lg hover:bg-gray-50 transition-colors shadow-sm"
            >
              ← Back to Home
            </a>
          </div>
        </div>

        {/* Alert */}
        {alert.message && (
          <Alert 
            type={alert.type} 
            message={alert.message} 
            onClose={() => setAlert({ type: '', message: '' })} 
          />
        )}

        {/* Model Status Banner */}
        <div className={`mb-6 rounded-lg p-4 ${
          isModelTrained 
            ? 'bg-green-50 border border-green-200' 
            : 'bg-yellow-50 border border-yellow-200'
        }`}>
          <div className="flex items-center justify-between">
            <div className="flex items-center">
              <span className="text-2xl mr-3">
                {isModelTrained ? '✅' : '⚠️'}
              </span>
              <div>
                <p className={`font-semibold ${
                  isModelTrained ? 'text-green-900' : 'text-yellow-900'
                }`}>
                  {isModelTrained 
                    ? 'Model is Trained and Ready' 
                    : 'Model Not Trained Yet'}
                </p>
                <p className={`text-sm ${
                  isModelTrained ? 'text-green-700' : 'text-yellow-700'
                }`}>
                  {isModelTrained 
                    ? 'You can now predict expense categories from descriptions' 
                    : 'Train the model to start making predictions'}
                </p>
              </div>
            </div>
            {modelStatus?.test_accuracy !== undefined && (
              <div className="text-right">
                <p className="text-sm text-gray-600">Test Accuracy</p>
                <p className="text-2xl font-bold text-gray-900">
                  {(modelStatus.test_accuracy * 100).toFixed(1)}%
                </p>
              </div>
            )}
          </div>
        </div>

        {/* Main Content Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Left Column - Training & Status */}
          <div className="lg:col-span-1 space-y-6">
            {/* Model Training Card */}
            <ModelTrainingCard onTrainingComplete={handleTrainingComplete} />
            
            {/* Quick Stats */}
            {modelStatus && isModelTrained && (
              <div className="bg-white rounded-lg shadow-md p-6">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">Quick Stats</h3>
                <div className="space-y-3">
                  <StatItem 
                    label="Categories" 
                    value={modelStatus.categories?.length || 0}
                    icon="🏷️"
                  />
                  <StatItem 
                    label="Training Records" 
                    value={modelStatus.training_records || 0}
                    icon="📊"
                  />
                  <StatItem 
                    label="Vocabulary" 
                    value={modelStatus.vocabulary_size || 0}
                    icon="📚"
                  />
                </div>
              </div>
            )}
          </div>

          {/* Middle Column - Category Prediction */}
          <div className="lg:col-span-1">
            <CategoryPredictionPanel isModelTrained={isModelTrained} />
          </div>

          {/* Right Column - Model Status */}
          <div className="lg:col-span-1">
            <ModelStatusDisplay 
              status={modelStatus} 
              loading={loading}
              onRefresh={fetchModelStatus}
            />
          </div>
        </div>

        {/* Information Section */}
        <div className="mt-6 grid grid-cols-1 md:grid-cols-3 gap-4">
          <InfoCard
            icon="🧠"
            title="Machine Learning"
            description="Uses TF-IDF vectorization and Multinomial Naive Bayes for text classification"
          />
          <InfoCard
            icon="📈"
            title="Real-time Training"
            description="Train models on-demand with immediate accuracy feedback and evaluation metrics"
          />
          <InfoCard
            icon="🎯"
            title="Category Prediction"
            description="Predict expense categories from natural language descriptions with confidence scores"
          />
        </div>

        {/* Footer */}
        <div className="mt-8 text-center text-sm text-gray-500">
          <p>ML Insights Dashboard | Phase 3: Machine Learning Integration</p>
        </div>
      </div>
    </div>
  );
};

// Helper Components
const StatItem = ({ label, value, icon }) => (
  <div className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
    <div className="flex items-center">
      <span className="text-xl mr-2">{icon}</span>
      <span className="text-sm text-gray-600">{label}</span>
    </div>
    <span className="text-lg font-bold text-gray-900">{value}</span>
  </div>
);

const InfoCard = ({ icon, title, description }) => (
  <div className="bg-white rounded-lg shadow-md p-4">
    <div className="text-3xl mb-2">{icon}</div>
    <h3 className="font-semibold text-gray-900 mb-1">{title}</h3>
    <p className="text-xs text-gray-600">{description}</p>
  </div>
);

export default MLInsightsPage;
