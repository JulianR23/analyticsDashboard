import { useState } from 'react';
import Table from '../common/Table';
import ProjectCard from './ProjectCard';
import EmptyState from '../common/EmptyState';
import LoadingSpinner from '../common/LoadingSpinner';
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

const ProjectsList = ({ projects, loading, onSort, currentSort }) => {
  const [viewMode, setViewMode] = useState('table');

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
        <div className="w-full min-w-[100px]">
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

  if (loading) {
    return <LoadingSpinner />;
  }

  if (projects.length === 0) {
    return <EmptyState message="No se encontraron proyectos" />;
  }

  return (
    <div>
      {/* View Toggle - Only on mobile */}
      <div className="flex justify-end mb-4 lg:hidden">
        <div className="inline-flex rounded-lg border border-gray-300 bg-white p-1">
          <button
            onClick={() => setViewMode('cards')}
            className={`px-4 py-2 rounded-md text-sm font-medium transition-colors ${
              viewMode === 'cards'
                ? 'bg-primary-600 text-white'
                : 'text-gray-700 hover:bg-gray-100'
            }`}
          >
            <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2V6zM14 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2V6zM4 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2v-2zM14 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2v-2z" />
            </svg>
          </button>
          <button
            onClick={() => setViewMode('table')}
            className={`px-4 py-2 rounded-md text-sm font-medium transition-colors ${
              viewMode === 'table'
                ? 'bg-primary-600 text-white'
                : 'text-gray-700 hover:bg-gray-100'
            }`}
          >
            <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 10h18M3 14h18m-9-4v8m-7 0h14a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z" />
            </svg>
          </button>
        </div>
      </div>

      {/* Desktop: Always table */}
      <div className="hidden lg:block">
        <Table columns={columns} data={projects} onSort={onSort} currentSort={currentSort} loading={false} />
      </div>

      {/* Mobile: Toggle between cards and table */}
      <div className="lg:hidden">
        {viewMode === 'cards' ? (
          <div className="grid grid-cols-1 gap-4">
            {projects.map((project) => (
              <ProjectCard key={project.id} project={project} />
            ))}
          </div>
        ) : (
          <div className="overflow-x-auto">
            <Table columns={columns} data={projects} onSort={onSort} currentSort={currentSort} loading={false} />
          </div>
        )}
      </div>
    </div>
  );
};

export default ProjectsList;