/**
 * Admin authentication service.
 */
import api from './api';

export const login = async (password) => {
  try {
    const response = await api.post('/admin/login/', { password });
    if (response.data.success) {
      // Store token (simple implementation, in production use JWT)
      localStorage.setItem('admin_token', 'authenticated');
      localStorage.setItem('admin_authenticated', 'true');
      return { success: true };
    }
    return { success: false, error: response.data.error || 'Login failed' };
  } catch (error) {
    return { success: false, error: error.message || 'Login failed' };
  }
};

export const logout = () => {
  localStorage.removeItem('admin_token');
  localStorage.removeItem('admin_authenticated');
};

export const isAuthenticated = () => {
  return localStorage.getItem('admin_token') === 'authenticated' &&
         localStorage.getItem('admin_authenticated') === 'true';
};


