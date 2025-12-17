/**
 * Axios instance with improved error handling and timeout protection for API requests.
 */
import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || '/api';

// Create axios instance with improved configuration
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000, // 30 seconds timeout
  // Add retry configuration
  retry: 3,
  retryDelay: 1000,
});

// Request interceptor
api.interceptors.request.use(
  (config) => {
    // Add auth token if available
    const token = localStorage.getItem('admin_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    
    // Add request timestamp for debugging
    config.metadata = { startTime: new Date() };
    
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => {
    // Calculate request duration
    const duration = new Date() - response.config.metadata.startTime;
    console.log(`API Request completed in ${duration}ms: ${response.config.method?.toUpperCase()} ${response.config.url}`);
    
    return response;
  },
  async (error) => {
    const config = error.config;
    
    // Handle network errors with retry logic
    if (!error.response && config && !config.__isRetryRequest) {
      config.__isRetryRequest = true;
      
      if (config.retry > 0) {
        console.log(`Retrying request to ${config.url}, attempts left: ${config.retry}`);
        
        // Wait before retry
        await new Promise(resolve => setTimeout(resolve, config.retryDelay));
        
        // Update retry count
        config.retry--;
        
        return api(config);
      }
    }
    
    // Handle network errors
    if (!error.response) {
      error.message = 'Network error. Please check your connection and try again.';
    } else {
      // Handle HTTP errors with better messaging
      const status = error.response.status;
      const data = error.response.data;
      
      switch (status) {
        case 400:
          error.message = data.error || data.detail || data.message || 'Invalid request. Please check your input.';
          break;
        case 401:
          error.message = 'Authentication required. Please login.';
          // Clear token and redirect to login (but not for login endpoint)
          localStorage.removeItem('admin_token');
          const requestUrl = error.config?.url || '';
          if (window.location.pathname.startsWith('/admin') && !requestUrl.includes('/admin/login/')) {
            // Use setTimeout to avoid navigation during request handling
            setTimeout(() => {
              window.location.href = '/admin/login';
            }, 100);
          }
          break;
        case 403:
          error.message = 'Access forbidden. You do not have permission.';
          break;
        case 404:
          error.message = data.error || data.detail || 'Resource not found.';
          break;
        case 408:
          error.message = 'Request timeout. The server took too long to respond. Please try again.';
          break;
        case 429:
          error.message = 'Too many requests. Please wait a moment before trying again.';
          break;
        case 500:
          error.message = 'Server error. Our team has been notified. Please try again later.';
          break;
        case 502:
        case 503:
        case 504:
          error.message = 'Service temporarily unavailable. Please try again in a few moments.';
          break;
        default:
          error.message = data.error || data.detail || data.message || 'An unexpected error occurred. Please try again.';
      }
    }
    
    // Log error for debugging
    console.error('API Error:', {
      url: error.config?.url,
      method: error.config?.method,
      status: error.response?.status,
      message: error.message,
      data: error.response?.data
    });
    
    return Promise.reject(error);
  }
);

// Add utility functions for common operations
export const apiUtils = {
  // Health check
  async healthCheck() {
    try {
      const response = await api.get('/health/');
      return { success: true, data: response.data };
    } catch (error) {
      return { success: false, error: error.message };
    }
  },
  
  // Timeout wrapper
  async withTimeout(promise, timeoutMs = 30000) {
    const timeoutPromise = new Promise((_, reject) => {
      setTimeout(() => reject(new Error('Request timeout')), timeoutMs);
    });
    
    return Promise.race([promise, timeoutPromise]);
  },
  
  // Retry wrapper with proper variable scoping
  async withRetry(promise, maxRetries = 3, initialDelay = 1000) {
    let lastError;
    let currentDelay = initialDelay;
    
    const retryFunction = async (i) => {
      if (i >= maxRetries) {
        throw lastError;
      }
      
      try {
        return await promise;
      } catch (error) {
        lastError = error;
        
        if (i < maxRetries) {
          console.log(`Retry attempt ${i + 1}/${maxRetries} failed, retrying in ${currentDelay}ms...`);
          await new Promise(resolve => setTimeout(resolve, currentDelay));
          currentDelay *= 2; // Exponential backoff
          
          return retryFunction(i + 1);
        } else {
          throw lastError;
        }
      }
    };
    
    return retryFunction(0);
  }
};

export default api;
