/**
 * Expense API client functions.
 */

import apiClient from './client';

/**
 * Create a new expense transaction
 * @param {Object} expenseData - Expense data {title, amount, category, date, description}
 * @returns {Promise} API response
 */
export const createExpense = async (expenseData) => {
  const response = await apiClient.post('/expenses', expenseData);
  return response.data;
};

/**
 * Get all expense transactions
 * @param {Object} filters - Optional filters {start_date, end_date, category, is_anomaly}
 * @returns {Promise} API response with expense list
 */
export const getAllExpenses = async (filters = {}) => {
  const params = new URLSearchParams();
  
  if (filters.start_date) params.append('start_date', filters.start_date);
  if (filters.end_date) params.append('end_date', filters.end_date);
  if (filters.category) params.append('category', filters.category);
  if (filters.is_anomaly !== undefined) params.append('is_anomaly', filters.is_anomaly);
  
  const queryString = params.toString();
  const url = queryString ? `/expenses?${queryString}` : '/expenses';
  
  const response = await apiClient.get(url);
  return response.data;
};

/**
 * Get a specific expense transaction by ID
 * @param {string} id - Expense ID
 * @returns {Promise} API response with expense data
 */
export const getExpenseById = async (id) => {
  const response = await apiClient.get(`/expenses/${id}`);
  return response.data;
};
