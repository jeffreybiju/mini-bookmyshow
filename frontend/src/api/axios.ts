import axios from 'axios';

const api = axios.create({
  baseURL: 'http://localhost:8000', // Target API Gateway Port
  withCredentials: true,             // Transmit HTTP-Only Cookies automatically
  headers: {
    'Content-Type': 'application/json',
  },
});

// Single-Retry Flag Guard to prevent infinite loops
let isRefreshing = false;

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    // Intercept 401 errors for protected endpoint calls
    if (
      error.response?.status === 401 &&
      !originalRequest.url?.includes('/auth/login') &&
      !originalRequest.url?.includes('/auth/refresh') &&
      !originalRequest.url?.includes('/auth/me')
    ) {
      originalRequest._retry = true;

      if (!isRefreshing) {
        isRefreshing = true;
        try {
          // Request new access token via refresh token cookie
          await axios.post(
            'http://localhost:8000/auth/refresh',
            {},
            { withCredentials: true }
          );
          isRefreshing = false;
          // Retry original failed request
          return api(originalRequest);
        } catch (refreshError) {
          isRefreshing = false;
          // Session completely expired — clear state and force login
          window.location.href = '/login';
          return Promise.reject(refreshError);
        }
      }
    }

    return Promise.reject(error);
  }
);

export default api;