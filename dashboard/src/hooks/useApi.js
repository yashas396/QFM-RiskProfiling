import { useState, useEffect, useCallback } from 'react';
import * as api from '../services/api';
import { mockData } from '../data/mockData';

// Check if API is available
const checkApiAvailable = async () => {
  try {
    await api.checkHealth();
    return true;
  } catch {
    return false;
  }
};

// Generic hook for API calls with loading/error states
export function useApiCall(apiFunction, initialData = null) {
  const [data, setData] = useState(initialData);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const execute = useCallback(async (...args) => {
    setLoading(true);
    setError(null);
    try {
      const result = await apiFunction(...args);
      setData(result);
      return result;
    } catch (err) {
      setError(err.message);
      throw err;
    } finally {
      setLoading(false);
    }
  }, [apiFunction]);

  return { data, loading, error, execute, setData };
}

// Hook for dashboard data with mock fallback
export function useDashboardData() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [isDemo, setIsDemo] = useState(false);

  useEffect(() => {
    const fetchData = async () => {
      setLoading(true);
      try {
        const isAvailable = await checkApiAvailable();
        if (isAvailable) {
          const stats = await api.getDashboardStats();
          setData(stats);
          setIsDemo(false);
        } else {
          // Use mock data
          setData(mockData.dashboardStats);
          setIsDemo(true);
        }
      } catch (err) {
        // Fallback to mock data on any error
        setData(mockData.dashboardStats);
        setIsDemo(true);
        setError(null);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  return { data, loading, error, isDemo };
}

// Hook for claims scoring
export function useClaimsScoring() {
  const [claims, setClaims] = useState([]);
  const [loading, setLoading] = useState(true);
  const [isDemo, setIsDemo] = useState(false);

  useEffect(() => {
    const loadClaims = async () => {
      try {
        const isAvailable = await checkApiAvailable();
        if (!isAvailable) {
          setClaims(mockData.claims);
          setIsDemo(true);
        }
      } catch {
        setClaims(mockData.claims);
        setIsDemo(true);
      } finally {
        setLoading(false);
      }
    };

    loadClaims();
  }, []);

  const scoreClaim = async (claimData) => {
    if (isDemo) {
      // Simulate scoring in demo mode
      const score = Math.random();
      return {
        ...claimData,
        fraud_probability: score,
        risk_tier: score > 0.8 ? 'Critical' : score > 0.6 ? 'High' : score > 0.4 ? 'Medium' : 'Low'
      };
    }
    return api.scoreClaim(claimData);
  };

  return { claims, setClaims, loading, isDemo, scoreClaim };
}

// Hook for provider risk
export function useProviderRisk() {
  const [providers, setProviders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [isDemo, setIsDemo] = useState(false);

  useEffect(() => {
    const loadProviders = async () => {
      try {
        const isAvailable = await checkApiAvailable();
        if (!isAvailable) {
          setProviders(mockData.providers);
          setIsDemo(true);
        }
      } catch {
        setProviders(mockData.providers);
        setIsDemo(true);
      } finally {
        setLoading(false);
      }
    };

    loadProviders();
  }, []);

  const calculateRisk = async (providerData) => {
    if (isDemo) {
      // Simulate risk calculation
      return {
        ...providerData,
        composite_score: Math.random(),
        components: {
          volume: Math.random(),
          amount: Math.random(),
          pattern: Math.random(),
          network: Math.random()
        }
      };
    }
    return api.calculateProviderRisk(providerData);
  };

  return { providers, setProviders, loading, isDemo, calculateRisk };
}

// Hook for audit optimization
export function useAuditOptimization() {
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [isDemo, setIsDemo] = useState(false);
  const [error, setError] = useState(null);

  const runOptimization = async (params) => {
    setLoading(true);
    setError(null);

    try {
      const isAvailable = await checkApiAvailable();
      if (isAvailable) {
        const result = await api.optimizeAudit(params);
        setResults(result);
        setIsDemo(false);
        return result;
      } else {
        // Simulate optimization results
        await new Promise(resolve => setTimeout(resolve, 2000));
        const mockResults = mockData.auditResults;
        setResults(mockResults);
        setIsDemo(true);
        return mockResults;
      }
    } catch (err) {
      setError(err.message);
      // Fallback to mock
      const mockResults = mockData.auditResults;
      setResults(mockResults);
      setIsDemo(true);
      return mockResults;
    } finally {
      setLoading(false);
    }
  };

  return { results, loading, error, isDemo, runOptimization };
}

// Hook for ring discovery
export function useRingDiscovery() {
  const [rings, setRings] = useState(null);
  const [loading, setLoading] = useState(false);
  const [isDemo, setIsDemo] = useState(false);
  const [error, setError] = useState(null);

  const discoverRings = async (params) => {
    setLoading(true);
    setError(null);

    try {
      const isAvailable = await checkApiAvailable();
      if (isAvailable) {
        const result = await api.discoverRings(params);
        setRings(result);
        setIsDemo(false);
        return result;
      } else {
        // Simulate ring discovery
        await new Promise(resolve => setTimeout(resolve, 1500));
        const mockRings = mockData.ringDiscovery;
        setRings(mockRings);
        setIsDemo(true);
        return mockRings;
      }
    } catch (err) {
      setError(err.message);
      const mockRings = mockData.ringDiscovery;
      setRings(mockRings);
      setIsDemo(true);
      return mockRings;
    } finally {
      setLoading(false);
    }
  };

  return { rings, loading, error, isDemo, discoverRings, setRings };
}

// Hook for quantum benchmarks
export function useQuantumBenchmarks() {
  const [benchmarks, setBenchmarks] = useState(null);
  const [loading, setLoading] = useState(true);
  const [isDemo, setIsDemo] = useState(false);

  useEffect(() => {
    const loadBenchmarks = async () => {
      try {
        const isAvailable = await checkApiAvailable();
        if (!isAvailable) {
          setBenchmarks(mockData.benchmarks);
          setIsDemo(true);
        }
      } catch {
        setBenchmarks(mockData.benchmarks);
        setIsDemo(true);
      } finally {
        setLoading(false);
      }
    };

    loadBenchmarks();
  }, []);

  const runBenchmark = async (params) => {
    setLoading(true);
    try {
      const isAvailable = await checkApiAvailable();
      if (isAvailable) {
        const result = await api.runBenchmark(params);
        setBenchmarks(result);
        setIsDemo(false);
        return result;
      } else {
        await new Promise(resolve => setTimeout(resolve, 3000));
        setBenchmarks(mockData.benchmarks);
        setIsDemo(true);
        return mockData.benchmarks;
      }
    } finally {
      setLoading(false);
    }
  };

  return { benchmarks, loading, isDemo, runBenchmark };
}
