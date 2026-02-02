import { format, parseISO } from 'date-fns';
import { es } from 'date-fns/locale';

export const formatCurrency = (value) => {
  if (value === null || value === undefined) return '-';
  return new Intl.NumberFormat('es-CO', {
    style: 'currency',
    currency: 'COP',
    minimumFractionDigits: 0,
  }).format(value);
};

export const formatNumber = (value, decimals = 0) => {
  if (value === null || value === undefined) return '-';
  return new Intl.NumberFormat('es-CO', {
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
  }).format(value);
};

export const formatPercentage = (value, decimals = 1) => {
  if (value === null || value === undefined) return '-';
  return `${formatNumber(value, decimals)}%`;
};

export const formatDate = (dateString, formatStr = 'dd/MM/yyyy') => {
  if (!dateString) return '-';
  try {
    const date = parseISO(dateString);
    return format(date, formatStr, { locale: es });
  } catch (error) {
    return dateString;
  }
};

export const formatDateTime = (dateString) => {
  return formatDate(dateString, 'dd/MM/yyyy HH:mm');
};

export const getPerformanceColor = (performance) => {
  if (performance >= 90) return 'text-green-600';
  if (performance >= 70) return 'text-blue-600';
  if (performance >= 50) return 'text-yellow-600';
  return 'text-red-600';
};

export const getPerformanceLabel = (performance) => {
  if (performance >= 90) return 'Excelente';
  if (performance >= 70) return 'Bueno';
  if (performance >= 50) return 'Regular';
  return 'Crítico';
};

export const truncateText = (text, maxLength = 50) => {
  if (!text) return '';
  if (text.length <= maxLength) return text;
  return `${text.substring(0, maxLength)}...`;
};