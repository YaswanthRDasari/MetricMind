import axios from 'axios';

// Create a configured axios instance
export const apiClient = axios.create({
  baseURL: '/apiUrl', // proxied explicitly to 8000 in vite dev server
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to attach JWT if available
apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('metricmind_token');
  if (token && config.headers) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Response interceptor to handle 401 globally
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response && error.response.status === 401) {
      localStorage.removeItem('metricmind_token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);
