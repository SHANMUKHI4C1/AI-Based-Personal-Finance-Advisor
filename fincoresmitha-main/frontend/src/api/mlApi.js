/**
 * ML API service for machine learning operations.
 * Handles model training, category prediction, and status retrieval.
 */

import apiClient from './client';

/**
 * Train the expense categorization model.
 * 
 * @returns {Promise} Response containing training results and accuracy metrics
 */
export const trainCategorizer = async () => {
  const response = await apiClient.post('/ml/train-categorizer');
  return response.data;
};

/**
 * Predict the category for an expense description.
 * 
 * @param {string} description - Expense description text
 * @returns {Promise} Response containing predicted category and confidence scores
 */
export const predictCategory = async (description) => {
  const response = await apiClient.post('/ml/predict-category', {
    description: description
  });
  return response.data;
};

/**
 * Get the current status and metadata of the categorizer model.
 * 
 * @returns {Promise} Response containing model status, accuracy, and metadata
 */
export const getModelStatus = async () => {
  const response = await apiClient.get('/ml/categorizer/status');
  return response.data;
};
