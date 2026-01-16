import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
});

// Request interceptor
api.interceptors.request.use(
  (config) => {
    // Add auth token if available
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor
api.interceptors.response.use(
  (response) => response.data,
  (error) => {
    const message = error.response?.data?.detail || error.message || 'An error occurred';
    console.error('API Error:', message);
    return Promise.reject(new Error(message));
  }
);

// Health check
export const checkHealth = () => api.get('/api/v1/health');

// Claims API
export const scoreClaim = (claimData) =>
  api.post('/api/v1/claims/score', claimData);

export const scoreBatchClaims = (claims) =>
  api.post('/api/v1/claims/score/batch', { claims });

// Provider Risk API
export const calculateProviderRisk = (providerData) =>
  api.post('/api/v1/providers/risk', providerData);

export const getProviderRiskBatch = (providers) =>
  api.post('/api/v1/providers/risk/batch', { providers });

// Audit Optimization API
export const optimizeAudit = (params) =>
  api.post('/api/v1/audit/optimize', params);

// Ring Discovery API
export const discoverRings = (params) =>
  api.post('/api/v1/ring/discover', params);

// Benchmark API
export const runBenchmark = (params) =>
  api.post('/api/v1/benchmark/run', params);

// Dashboard Stats API (custom aggregations)
export const getDashboardStats = () =>
  api.get('/api/v1/dashboard/stats');

export const getRecentAlerts = () =>
  api.get('/api/v1/dashboard/alerts');

export default api;
