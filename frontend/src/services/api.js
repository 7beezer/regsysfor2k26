/**
 * Axios instance with error handling for API requests.
 */
import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || '/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000, // 30 seconds
});

// Request interceptor
api.interceptors.request.use(
  (config) => {
    // Add auth token if available
    const token = localStorage.getItem('admin_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => {
    return response;
  },
  (error) => {
    // Handle network errors
    if (!error.response) {
      error.message = 'Network error. Please check your connection.';
    } else {
      // Handle HTTP errors
      const status = error.response.status;
      const data = error.response.data;
      
      switch (status) {
        case 400:
          error.message = data.error || data.message || 'Invalid request. Please check your input.';
          break;
        case 401:
          error.message = 'Authentication required. Please login.';
          // Clear token and redirect to login (but not for login endpoint)
          localStorage.removeItem('admin_token');
          const requestUrl = error.config?.url || '';
          if (window.location.pathname.startsWith('/admin') && !requestUrl.includes('/admin/login/')) {
            window.location.href = '/admin/login';
          }
          break;
        case 403:
          error.message = 'Access forbidden. You do not have permission.';
          break;
        case 404:
          error.message = data.error || 'Resource not found.';
          break;
        case 500:
          error.message = 'Server error. Please try again later.';
          break;
        default:
          error.message = data.error || data.message || 'An error occurred. Please try again.';
      }
    }
    
    return Promise.reject(error);
  }
);

export default api;


