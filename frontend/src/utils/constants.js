export const API_BASE_URL = 'http://127.0.0.1:8000';

export const API_ENDPOINTS = {
  TOKEN: '/api/auth/login/',
  PROJECTS: '/api/projects/',
  ACTIVITIES: '/api/activities/',
  INDICATORS: '/api/indicators/',
  REPORTS: '/api/reports/',
  DASHBOARD_SUMMARY: '/api/dashboard/summary/',
};

export const PROJECT_STATUS = {
  PLANNING: 'PLANNING',
  IN_PROGRESS: 'IN_PROGRESS',
  PAUSED: 'PAUSED',
  COMPLETED: 'COMPLETED',
  CANCELLED: 'CANCELLED',
};

export const PROJECT_STATUS_LABELS = {
  PLANNING: 'Planificación',
  IN_PROGRESS: 'En Progreso',
  PAUSED: 'Pausado',
  COMPLETED: 'Completado',
  CANCELLED: 'Cancelado',
};

export const PROJECT_STATUS_COLORS = {
  PLANNING: 'bg-gray-100 text-gray-800',
  IN_PROGRESS: 'bg-blue-100 text-blue-800',
  PAUSED: 'bg-yellow-100 text-yellow-800',
  COMPLETED: 'bg-green-100 text-green-800',
  CANCELLED: 'bg-red-100 text-red-800',
};

export const PERFORMANCE_THRESHOLDS = {
  EXCELLENT: 90,
  GOOD: 70,
  FAIR: 50,
  POOR: 0,
};

export const ITEMS_PER_PAGE = 20;