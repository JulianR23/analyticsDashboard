import apiClient from '../client';
import { API_ENDPOINTS } from '../../utils/constants';

// Helper para limpiar parámetros vacíos
const cleanParams = (params) => {
  const cleaned = {};
  Object.keys(params).forEach((key) => {
    const value = params[key];
    // Solo incluir si el valor no es null, undefined o string vacío
    if (value !== null && value !== undefined && value !== '') {
      cleaned[key] = value;
    }
  });
  return cleaned;
};

export const authAPI = {
  login: async (username, password) => {
    const response = await apiClient.post(API_ENDPOINTS.TOKEN, {
      username,
      password,
    });
    return response.data;
  },
};

export const dashboardAPI = {
  getSummary: async () => {
    const response = await apiClient.get(API_ENDPOINTS.DASHBOARD_SUMMARY);
    return response.data;
  },
};

export const projectsAPI = {
  getAll: async (params = {}) => {
    const response = await apiClient.get(API_ENDPOINTS.PROJECTS, { params: cleanParams(params) });
    return response.data;
  },

  getById: async (id) => {
    const response = await apiClient.get(`${API_ENDPOINTS.PROJECTS}${id}/`);
    return response.data;
  },

  getStatistics: async (id) => {
    const response = await apiClient.get(`${API_ENDPOINTS.PROJECTS}${id}/statistics/`);
    return response.data;
  },

  create: async (data) => {
    const response = await apiClient.post(API_ENDPOINTS.PROJECTS, data);
    return response.data;
  },

  update: async (id, data) => {
    const response = await apiClient.patch(`${API_ENDPOINTS.PROJECTS}${id}/`, data);
    return response.data;
  },

  delete: async (id) => {
    const response = await apiClient.delete(`${API_ENDPOINTS.PROJECTS}${id}/`);
    return response.data;
  },

  changeStatus: async (id, status) => {
    const response = await apiClient.post(
      `${API_ENDPOINTS.PROJECTS}${id}/change_status/`,
      { status }
    );
    return response.data;
  },
};

export const activitiesAPI = {
  getAll: async (params = {}) => {
    const response = await apiClient.get(API_ENDPOINTS.ACTIVITIES, { params: cleanParams(params) });
    return response.data;
  },

  updateProgress: async (id, completion) => {
    const response = await apiClient.post(
      `${API_ENDPOINTS.ACTIVITIES}${id}/update_progress/`,
      { completion }
    );
    return response.data;
  },
};

export const indicatorsAPI = {
  getAll: async (params = {}) => {
    const response = await apiClient.get(API_ENDPOINTS.INDICATORS, { params: cleanParams(params) });
    return response.data;
  },

  getCritical: async () => {
    const response = await apiClient.get(`${API_ENDPOINTS.INDICATORS}critical/`);
    return response.data;
  },
};