/**
 * Income API client functions.
 */

import apiClient from './client';

/**
 * Create a new income transaction
 * @param {Object} incomeData - Income data {title, amount, category, date, description}
 * @returns {Promise} API response
 */
export const createIncome = async (incomeData) => {
  const response = await apiClient.post('/income', incomeData);
  return response.data;
};

/**
 * Get all income transactions
 * @param {Object} filters - Optional filters {start_date, end_date, category}
 * @returns {Promise} API response with income list
 */
export const getAllIncome = async (filters = {}) => {
  const params = new URLSearchParams();
  
  if (filters.start_date) params.append('start_date', filters.start_date);
  if (filters.end_date) params.append('end_date', filters.end_date);
  if (filters.category) params.append('category', filters.category);
  
  const queryString = params.toString();
  const url = queryString ? `/income?${queryString}` : '/income';
  
  const response = await apiClient.get(url);
  return response.data;
};

/**
 * Get a specific income transaction by ID
 * @param {string} id - Income ID
 * @returns {Promise} API response with income data
 */
export const getIncomeById = async (id) => {
  const response = await apiClient.get(`/income/${id}`);
  return response.data;
};
