import { useState, useEffect, useCallback } from 'react';
import { dashboardAPI } from '../api/endpoints/dashboard';

const useDashboardSummary = () => {
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const fetchSummary = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await dashboardAPI.getSummary();
      setSummary(data);
    } catch (err) {
      const errorMessage = err.response?.data?.detail || 'Error al cargar resumen';
      setError(errorMessage);
      setSummary(null);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchSummary();
  }, []);

  return {
    summary,
    loading,
    error,
    refetch: fetchSummary,
  };
};

export default useDashboardSummary;