/**
 * API service for SmartStock backend co// Sales API
export const salesApi = {
  getAll: () => api.get('/sales/'),
  getById: (id) => api.get(`/sales/${id}`),
  getByProduct: (productId) => api.get(`/sales/product/${productId}`),
  create: (saleData) => api.post('/sales/', saleData),
  update: (id, saleData) => api.put(`/sales/${id}`, saleData),
  delete: (id) => api.delete(`/sales/${id}`)
};

// Forecast API
export const forecastApi = {
  getForProduct: (productId, days = 30) => 
    api.get(`/forecast/product/${productId}?days=${days}`)
};

// Reorder API
export const reorderApi = {
  getRecommendation: (productId) => 
    api.get(`/reorder/product/${productId}`),
  getAllRecommendations: () => 
    api.get('/reorder/')
};cation
 * Base URL configured to work with Vite proxy
 */
import axios from 'axios';

const API_BASE_URL = '/api/v1';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Products API
export const productsApi = {
  getAll: (skip = 0, limit = 50) => 
    api.get(`/products/?skip=${skip}&limit=${limit}`),
  
  getById: (id) => 
    api.get(`/products/${id}`),
  
  create: (data) => 
    api.post('/products/', data),
  
  update: (id, data) => 
    api.put(`/products/${id}`, data),
  
  delete: (id) => 
    api.delete(`/products/${id}`),
};

// Sales API
export const salesApi = {
  create: (data) => 
    api.post('/sales/', data),
  
  bulkCreate: (salesData) => 
    api.post('/sales/bulk', { sales: salesData }),
  
  getByProduct: (productId, limit = 365) => 
    api.get(`/sales/by_product/${productId}?limit=${limit}`),
};

// Forecast API
export const forecastApi = {
  getForProduct: (productId, days = 30) => 
    api.get(`/forecast/${productId}?days=${days}`),
};

// Reorder API
export const reorderApi = {
  getRecommendation: (productId) => 
    api.get(`/reorder/${productId}`),
};

// Metrics API
export const metricsApi = {
  getAll: () => 
    api.get('/metrics/'),
};

// Health check
export const healthApi = {
  check: () => 
    api.get('/health'),
};

export default api;