import { useState, useEffect, useCallback, useRef } from 'react';
import { projectsAPI } from '../api/endpoints/dashboard';

const useProjects = (initialParams = {}) => {
  const [projects, setProjects] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [pagination, setPagination] = useState({
    count: 0,
    next: null,
    previous: null,
  });
  const initialParamsRef = useRef(initialParams);

  const fetchProjects = useCallback(async (params = {}) => {
    setLoading(true);
    setError(null);
    try {
      const data = await projectsAPI.getAll({ ...initialParamsRef.current, ...params });
      setProjects(data.results || []);
      setPagination({
        count: data.count,
        next: data.next,
        previous: data.previous,
      });
    } catch (err) {
      const errorMessage = err.response?.data?.detail || 'Error al cargar proyectos';
      setError(errorMessage);
      setProjects([]);
    } finally {
      setLoading(false);
    }
  }, []);

  const refetch = useCallback(() => {
    fetchProjects();
  }, [fetchProjects]);

  useEffect(() => {
    fetchProjects();
  }, []);

  return {
    projects,
    loading,
    error,
    pagination,
    refetch,
    fetchProjects,
  };
};

export default useProjects;