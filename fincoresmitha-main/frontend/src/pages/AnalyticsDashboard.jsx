/**
 * Analytics Dashboard Page - Expense Prediction
 * Displays expense forecasting, trends, and model performance
 */

import { useState, useEffect } from 'react';
import {
  LineChart,
  Line,
  AreaChart,
  Area,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer
} from 'recharts';
import {
  getModelStatus,
  trainPredictionModel,
  getPredictions,
  getModelMetrics,
  getSpendingTrends
} from '../api/analyticsApi';
import Alert from '../components/common/Alert';
import LoadingSpinner from '../components/common/LoadingSpinner';

const AnalyticsDashboard = () => {
  // State management
  const [modelStatus, setModelStatus] = useState(null);
  const [predictions, setPredictions] = useState(null);
  const [metrics, setMetrics] = useState(null);
  const [trends, setTrends] = useState(null);
  const [selectedHorizon, setSelectedHorizon] = useState(3);
  const [loading, setLoading] = useState(true);
  const [training, setTraining] = useState(false);
  const [predicting, setPredicting] = useState(false);
  const [alert, setAlert] = useState({ type: '', message: '' });

  // Fetch all data on mount
  useEffect(() => {
    fetchAllData();
  }, []);

  const fetchAllData = async () => {
    try {
      setLoading(true);
      await Promise.all([
        fetchModelStatus(),
        fetchSpendingTrends(),
        fetchMetrics()
      ]);
    } catch (error) {
      console.error('Error fetching data:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchModelStatus = async () => {
    try {
      const response = await getModelStatus();
      setModelStatus(response.data);
      
      // If model is trained, fetch predictions
      if (response.data?.is_trained) {
        await fetchPredictions(selectedHorizon);
      }
    } catch (error) {
      console.error('Error fetching model status:', error);
      showAlert('error', 'Failed to load model status');
    }
  };

  const fetchPredictions = async (months) => {
    try {
      setPredicting(true);
      const response = await getPredictions(months);
      setPredictions(response.data);
    } catch (error) {
      console.error('Error fetching predictions:', error);
      if (error.error === 'Not Found') {
        setPredictions(null);
      } else {
        showAlert('error', error.message || 'Failed to load predictions');
      }
    } finally {
      setPredicting(false);
    }
  };

  const fetchMetrics = async () => {
    try {
      const response = await getModelMetrics();
      setMetrics(response.data);
    } catch (error) {
      console.error('Error fetching metrics:', error);
    }
  };

  const fetchSpendingTrends = async () => {
    try {
      const response = await getSpendingTrends();
      setTrends(response.data);
    } catch (error) {
      console.error('Error fetching trends:', error);
      showAlert('error', 'Failed to load spending trends');
    }
  };

  const handleTrain = async () => {
    try {
      setTraining(true);
      showAlert('info', 'Training model... This may take a few seconds.');
      
      const response = await trainPredictionModel({ test_size: 0.2 });
      
      if (response.data?.success) {
        showAlert('success', 'Model trained successfully!');
        await fetchAllData();
      } else {
        showAlert('error', 'Training failed');
      }
    } catch (error) {
      console.error('Training error:', error);
      showAlert('error', error.message || 'Failed to train model');
    } finally {
      setTraining(false);
    }
  };

  const handleHorizonChange = async (months) => {
    setSelectedHorizon(months);
    if (modelStatus?.is_trained) {
      await fetchPredictions(months);
    }
  };

  const showAlert = (type, message) => {
    setAlert({ type, message });
    setTimeout(() => setAlert({ type: '', message: '' }), 5000);
  };

  // Format currency
  const formatCurrency = (value) => {
    return `₹${value?.toLocaleString('en-IN', { maximumFractionDigits: 0 })}`;
  };

  // Prepare chart data
  const getChartData = () => {
    if (!trends?.monthly_data) return [];
    
    const historical = trends.monthly_data.map(item => ({
      month: item.month,
      actual: item.total_amount,
      type: 'historical'
    }));

    if (!predictions?.predictions) return historical;

    const predicted = predictions.predictions.map(pred => ({
      month: `Pred +${pred.month_offset}`,
      predicted: pred.predicted_amount,
      lowerBound: pred.lower_bound,
      upperBound: pred.upper_bound,
      type: 'forecast'
    }));

    return [...historical, ...predicted];
  };

  const chartData = getChartData();

  // Loading state
  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-indigo-50 via-blue-50 to-purple-100 flex items-center justify-center">
        <LoadingSpinner />
      </div>
    );
  }

  // Model not trained state
  const isModelTrained = modelStatus?.is_trained || false;
  const hasData = trends?.total_months > 0;
  const hasSufficientData = trends?.data_sufficiency?.sufficient || false;

  return (
    <div className="min-h-screen bg-gradient-to-br from-indigo-50 via-blue-50 to-purple-100 p-4 md:p-8">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="mb-6">
          <div className="flex flex-col md:flex-row md:items-center md:justify-between">
            <div className="mb-4 md:mb-0">
              <h1 className="text-3xl font-bold text-gray-900 mb-2 flex items-center">
                📊 Expense Prediction Dashboard
              </h1>
              <p className="text-gray-600">
                AI-powered expense forecasting using Linear Regression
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
          <div className="flex items-center justify-between flex-wrap gap-4">
            <div className="flex items-center">
              <span className="text-2xl mr-3">
                {isModelTrained ? '✅' : '⚠️'}
              </span>
              <div>
                <p className={`font-semibold ${
                  isModelTrained ? 'text-green-900' : 'text-yellow-900'
                }`}>
                  {isModelTrained 
                    ? 'Prediction Model is Trained' 
                    : 'Prediction Model Not Trained'}
                </p>
                <p className={`text-sm ${
                  isModelTrained ? 'text-green-700' : 'text-yellow-700'
                }`}>
                  {isModelTrained 
                    ? `Last trained: ${new Date(modelStatus.trained_at).toLocaleString()}` 
                    : hasSufficientData 
                      ? 'You have sufficient data. Click "Train Model" to start.' 
                      : 'Add at least 3 months of expenses to enable training.'}
                </p>
              </div>
            </div>
            {hasSufficientData && (
              <button
                onClick={handleTrain}
                disabled={training}
                className={`px-6 py-2 rounded-lg font-medium transition-colors ${
                  training
                    ? 'bg-gray-400 text-white cursor-not-allowed'
                    : 'bg-blue-600 text-white hover:bg-blue-700'
                }`}
              >
                {training ? 'Training...' : isModelTrained ? 'Retrain Model' : 'Train Model'}
              </button>
            )}
          </div>
        </div>

        {/* No Data State */}
        {!hasData && (
          <div className="bg-white rounded-lg shadow-md p-8 text-center">
            <div className="text-6xl mb-4">📝</div>
            <h3 className="text-xl font-semibold text-gray-900 mb-2">
              No Expense Data Available
            </h3>
            <p className="text-gray-600 mb-6 max-w-2xl mx-auto">
              To use the expense prediction feature, you need to add historical expense data first. 
              The prediction model requires at least 3 months of expense records to generate accurate forecasts.
            </p>
            <div className="flex justify-center gap-4">
              <a
                href="/expenses"
                className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 font-medium"
              >
                Add Expenses
              </a>
              <a
                href="/income"
                className="px-6 py-3 bg-green-600 text-white rounded-lg hover:bg-green-700 font-medium"
              >
                Add Income
              </a>
            </div>
          </div>
        )}

        {/* Insufficient Data State */}
        {hasData && !hasSufficientData && (
          <div className="bg-white rounded-lg shadow-md p-8 text-center mb-6">
            <div className="text-6xl mb-4">📈</div>
            <h3 className="text-xl font-semibold text-gray-900 mb-2">
              More Data Needed for Predictions
            </h3>
            <p className="text-gray-600 mb-4">
              You have <strong>{trends.total_months} month(s)</strong> of expense data. 
              You need at least <strong>3 months</strong> to train the prediction model.
            </p>
            <p className="text-sm text-gray-500">
              Keep adding expenses, and you'll be able to generate forecasts soon!
            </p>
          </div>
        )}

        {/* Main Content - Only show if data exists */}
        {hasData && (
          <div className="space-y-6">
            {/* Spending Trends Section */}
            <div className="bg-white rounded-lg shadow-md p-6">
              <h2 className="text-xl font-bold text-gray-900 mb-4">
                Historical Spending Trends
              </h2>
              
              {trends.summary && (
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
                  <div className="bg-blue-50 p-4 rounded-lg">
                    <p className="text-sm text-blue-600 font-medium">Average Monthly</p>
                    <p className="text-2xl font-bold text-blue-900">
                      {formatCurrency(trends.summary.avg_monthly_expense)}
                    </p>
                  </div>
                  <div className="bg-green-50 p-4 rounded-lg">
                    <p className="text-sm text-green-600 font-medium">Min Monthly</p>
                    <p className="text-2xl font-bold text-green-900">
                      {formatCurrency(trends.summary.min_monthly_expense)}
                    </p>
                  </div>
                  <div className="bg-red-50 p-4 rounded-lg">
                    <p className="text-sm text-red-600 font-medium">Max Monthly</p>
                    <p className="text-2xl font-bold text-red-900">
                      {formatCurrency(trends.summary.max_monthly_expense)}
                    </p>
                  </div>
                  <div className="bg-purple-50 p-4 rounded-lg">
                    <p className="text-sm text-purple-600 font-medium">Total Months</p>
                    <p className="text-2xl font-bold text-purple-900">
                      {trends.total_months}
                    </p>
                  </div>
                </div>
              )}

              {trends.monthly_data && trends.monthly_data.length > 0 && (
                <ResponsiveContainer width="100%" height={300}>
                  <BarChart data={trends.monthly_data}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis 
                      dataKey="month" 
                      tick={{ fontSize: 12 }}
                      angle={-45}
                      textAnchor="end"
                      height={80}
                    />
                    <YAxis 
                      tick={{ fontSize: 12 }}
                      tickFormatter={(value) => `₹${(value/1000).toFixed(0)}k`}
                    />
                    <Tooltip 
                      formatter={(value) => formatCurrency(value)}
                      contentStyle={{ backgroundColor: 'white', border: '1px solid #ccc' }}
                    />
                    <Bar dataKey="total_amount" fill="#3B82F6" name="Expenses" />
                  </BarChart>
                </ResponsiveContainer>
              )}
            </div>

            {/* Forecast Section - Only if model is trained */}
            {isModelTrained && (
              <>
                {/* Forecast Controls */}
                <div className="bg-white rounded-lg shadow-md p-6">
                  <h2 className="text-xl font-bold text-gray-900 mb-4">
                    Expense Forecast
                  </h2>
                  
                  <div className="mb-6">
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Forecast Horizon
                    </label>
                    <div className="flex gap-2 flex-wrap">
                      {[1, 3, 6, 12].map(months => (
                        <button
                          key={months}
                          onClick={() => handleHorizonChange(months)}
                          disabled={predicting}
                          className={`px-4 py-2 rounded-lg font-medium transition-colors ${
                            selectedHorizon === months
                              ? 'bg-blue-600 text-white'
                              : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                          } ${predicting ? 'opacity-50 cursor-not-allowed' : ''}`}
                        >
                          {months} Month{months > 1 ? 's' : ''}
                        </button>
                      ))}
                    </div>
                  </div>

                  {predicting ? (
                    <div className="flex justify-center py-8">
                      <LoadingSpinner />
                    </div>
                  ) : predictions?.predictions ? (
                    <>
                      {/* Prediction Summary */}
                      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
                        {predictions.predictions.slice(0, 3).map((pred, idx) => (
                          <div key={idx} className="bg-indigo-50 p-4 rounded-lg">
                            <p className="text-sm text-indigo-600 font-medium">
                              Month +{pred.month_offset}
                            </p>
                            <p className="text-2xl font-bold text-indigo-900">
                              {formatCurrency(pred.predicted_amount)}
                            </p>
                            <p className="text-xs text-indigo-600 mt-1">
                              Range: {formatCurrency(pred.lower_bound)} - {formatCurrency(pred.upper_bound)}
                            </p>
                          </div>
                        ))}
                      </div>

                      {/* Combined Chart */}
                      <ResponsiveContainer width="100%" height={400}>
                        <AreaChart data={chartData}>
                          <CartesianGrid strokeDasharray="3 3" />
                          <XAxis 
                            dataKey="month" 
                            tick={{ fontSize: 12 }}
                            angle={-45}
                            textAnchor="end"
                            height={80}
                          />
                          <YAxis 
                            tick={{ fontSize: 12 }}
                            tickFormatter={(value) => `₹${(value/1000).toFixed(0)}k`}
                          />
                          <Tooltip 
                            formatter={(value, name) => [formatCurrency(value), name]}
                            contentStyle={{ backgroundColor: 'white', border: '1px solid #ccc' }}
                          />
                          <Legend />
                          <Area
                            type="monotone"
                            dataKey="actual"
                            stroke="#3B82F6"
                            fill="#93C5FD"
                            name="Historical Expenses"
                            connectNulls
                          />
                          <Area
                            type="monotone"
                            dataKey="predicted"
                            stroke="#8B5CF6"
                            fill="#C4B5FD"
                            strokeDasharray="5 5"
                            name="Predicted Expenses"
                            connectNulls
                          />
                        </AreaChart>
                      </ResponsiveContainer>

                      <p className="text-xs text-gray-500 mt-4 text-center">
                        95% Confidence Interval: Predictions shown with ±2 standard errors. 
                        Dashed lines represent forecasted values.
                      </p>
                    </>
                  ) : (
                    <p className="text-gray-500 text-center py-4">
                      No predictions available. Click a forecast horizon above to generate predictions.
                    </p>
                  )}
                </div>

                {/* Model Performance Metrics */}
                {metrics?.available && (
                  <div className="bg-white rounded-lg shadow-md p-6">
                    <h2 className="text-xl font-bold text-gray-900 mb-4">
                      Model Performance Metrics
                    </h2>
                    
                    <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4 mb-6">
                      <p className="text-sm text-yellow-800">
                        <strong>Note:</strong> These metrics evaluate model performance on historical data. 
                        They do not guarantee future prediction accuracy. Actual expenses may vary based on 
                        lifestyle changes, economic factors, and unforeseen events.
                      </p>
                    </div>

                    <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                      <div className="text-center p-4 bg-gray-50 rounded-lg">
                        <p className="text-sm text-gray-600 mb-2">Mean Absolute Error (MAE)</p>
                        <p className="text-3xl font-bold text-gray-900">
                          {formatCurrency(metrics.metrics.test_mae)}
                        </p>
                        <p className="text-xs text-gray-500 mt-2">
                          Average prediction error
                        </p>
                      </div>

                      <div className="text-center p-4 bg-gray-50 rounded-lg">
                        <p className="text-sm text-gray-600 mb-2">Root Mean Square Error (RMSE)</p>
                        <p className="text-3xl font-bold text-gray-900">
                          {formatCurrency(metrics.metrics.test_rmse)}
                        </p>
                        <p className="text-xs text-gray-500 mt-2">
                          Penalizes large errors
                        </p>
                      </div>

                      <div className="text-center p-4 bg-gray-50 rounded-lg">
                        <p className="text-sm text-gray-600 mb-2">R² Score (Coefficient of Determination)</p>
                        <p className="text-3xl font-bold text-gray-900">
                          {metrics.metrics.test_r2.toFixed(4)}
                        </p>
                        <p className="text-xs text-gray-500 mt-2">
                          Variance explained (-∞ to 1)
                        </p>
                      </div>
                    </div>

                    <div className="mt-6 p-4 bg-gray-50 rounded-lg">
                      <p className="text-sm text-gray-700">
                        <strong>Model Quality:</strong> {metrics.metrics.quality}
                      </p>
                      <p className="text-sm text-gray-600 mt-2">
                        {metrics.metrics.interpretation}
                      </p>
                      {modelStatus.training_months && (
                        <p className="text-sm text-gray-600 mt-2">
                          Trained on {modelStatus.training_months} months, tested on {modelStatus.testing_months} months.
                        </p>
                      )}
                    </div>
                  </div>
                )}
              </>
            )}
          </div>
        )}

        {/* Footer Info */}
        <div className="mt-8 text-center text-sm text-gray-500">
          <p>
            Powered by Linear Regression | Phase 4: Python Analytics Module
          </p>
        </div>
      </div>
    </div>
  );
};

export default AnalyticsDashboard;
