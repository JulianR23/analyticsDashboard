import { useState } from 'react';
import Table from '../common/Table';
import {
  PROJECT_STATUS_LABELS,
  PROJECT_STATUS_COLORS,
} from '../../utils/constants';
import {
  formatCurrency,
  formatPercentage,
  formatDate,
  getPerformanceColor,
  truncateText,
} from '../../utils/formatters';

const ProjectsTable = ({ projects, loading, onSort, currentSort }) => {
  const columns = [
    {
      field: 'name',
      header: 'Proyecto',
      sortable: true,
      render: (row) => (
        <div>
          <div className="font-medium text-gray-900">{truncateText(row.name, 30)}</div>
          <div className="text-xs text-gray-500">{row.client}</div>
        </div>
      ),
    },
    {
      field: 'manager_name',
      header: 'Gerente',
      sortable: true,
    },
    {
      field: 'status',
      header: 'Estado',
      sortable: true,
      render: (row) => (
        <span className={`px-3 py-1 rounded-full text-xs font-medium ${PROJECT_STATUS_COLORS[row.status]}`}>
          {PROJECT_STATUS_LABELS[row.status]}
        </span>
      ),
    },
    {
      field: 'actual_progress',
      header: 'Progreso',
      sortable: true,
      render: (row) => (
        <div className="w-full">
          <div className="flex items-center justify-between mb-1">
            <span className="text-sm font-medium">{formatPercentage(row.actual_progress)}</span>
          </div>
          <div className="w-full bg-gray-200 rounded-full h-2">
            <div
              className="bg-primary-600 h-2 rounded-full transition-all"
              style={{ width: `${Math.min(row.actual_progress, 100)}%` }}
            />
          </div>
        </div>
      ),
    },
    {
      field: 'performance',
      header: 'Rendimiento',
      sortable: true,
      render: (row) => (
        <span className={`font-semibold ${getPerformanceColor(row.performance)}`}>
          {formatPercentage(row.performance)}
        </span>
      ),
    },
    {
      field: 'budget',
      header: 'Presupuesto',
      sortable: true,
      render: (row) => <span className="text-sm">{formatCurrency(row.budget)}</span>,
    },
    {
      field: 'start_date',
      header: 'Fecha Inicio',
      sortable: true,
      render: (row) => <span className="text-sm">{formatDate(row.start_date)}</span>,
    },
    {
      field: 'end_date',
      header: 'Fecha Fin',
      sortable: true,
      render: (row) => <span className="text-sm">{formatDate(row.end_date)}</span>,
    },
  ];

  return <Table columns={columns} data={projects} onSort={onSort} currentSort={currentSort} loading={loading} />;
};

export default ProjectsTable;