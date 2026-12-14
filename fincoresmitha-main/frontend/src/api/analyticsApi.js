/**
 * Analytics API client functions for expense prediction and trends.
 */

import apiClient from './client';

/**
 * Get prediction model status
 * @returns {Promise} API response with model status
 */
export const getModelStatus = async () => {
  const response = await apiClient.get('/analytics/status');
  return response.data;
};

/**
 * Train the prediction model
 * @param {Object} options - Training options {test_size}
 * @returns {Promise} API response with training results
 */
export const trainPredictionModel = async (options = {}) => {
  const response = await apiClient.post('/analytics/train', options);
  return response.data;
};

/**
 * Get future expense predictions
 * @param {number} monthsAhead - Number of months to predict (1-12)
 * @returns {Promise} API response with predictions
 */
export const getPredictions = async (monthsAhead = 1) => {
  const response = await apiClient.get(`/analytics/predict?months_ahead=${monthsAhead}`);
  return response.data;
};

/**
 * Get model evaluation metrics
 * @returns {Promise} API response with metrics
 */
export const getModelMetrics = async () => {
  const response = await apiClient.get('/analytics/metrics');
  return response.data;
};

/**
 * Get spending trends
 * @param {Object} filters - Optional date filters {start_date, end_date}
 * @returns {Promise} API response with spending trends
 */
export const getSpendingTrends = async (filters = {}) => {
  const params = new URLSearchParams();
  
  if (filters.start_date) params.append('start_date', filters.start_date);
  if (filters.end_date) params.append('end_date', filters.end_date);
  
  const queryString = params.toString();
  const url = queryString ? `/analytics/trends?${queryString}` : '/analytics/trends';
  
  const response = await apiClient.get(url);
  return response.data;
};
