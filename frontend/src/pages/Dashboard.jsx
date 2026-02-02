import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import useAuthStore from '../store/authStore';
import useDashboardSummary from '../hooks/useDashboardSummary';
import useProjects from '../hooks/useProjects';
import KPICard from '../components/dashboard/KpiCard';
import ProjectsList from '../components/dashboard/ProjectsList';
import PerformanceChart from '../components/dashboard/PerformanceChart';
import ProgressChart from '../components/dashboard/ProgressChart';
import TimelineChart from '../components/dashboard/TimelineChart';
import CriticalIndicators from '../components/dashboard/CriticalIndicators';
import Filters from '../components/dashboard/Filters';
import LoadingSpinner from '../components/common/LoadingSpinner';
import ErrorMessage from '../components/common/ErrorMessage';
import { formatNumber, formatPercentage } from '../utils/formatters';

const Dashboard = () => {
  const navigate = useNavigate();
  const { logout, isAuthenticated } = useAuthStore();
  const { summary, loading: summaryLoading, error: summaryError, refetch: refetchSummary } = useDashboardSummary();
  const [filters, setFilters] = useState({});
  const [sortConfig, setSortConfig] = useState({ field: 'created_at', direction: 'desc' });
  const { projects, loading: projectsLoading, error: projectsError, refetch: refetchProjects, fetchProjects } = useProjects();

  useEffect(() => {
    if (!isAuthenticated) {
      navigate('/login');
    }
  }, [isAuthenticated, navigate]);

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const handleFilterChange = (newFilters) => {
    setFilters(newFilters);
    const params = {
      ...newFilters,
      ordering: sortConfig.direction === 'desc' ? `-${sortConfig.field}` : sortConfig.field,
    };
    fetchProjects(params);
  };

  const handleReset = () => {
    setFilters({});
    setSortConfig({ field: 'created_at', direction: 'desc' });
    fetchProjects({ ordering: '-created_at' });
  };

  const handleSort = (field, direction) => {
    setSortConfig({ field, direction });
    const params = {
      ...filters,
      ordering: direction === 'desc' ? `-${field}` : field,
    };
    fetchProjects(params);
  };

  const handleRefresh = () => {
    refetchSummary();
    refetchProjects();
  };

  if (!isAuthenticated) {
    return <LoadingSpinner fullScreen />;
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white shadow-sm border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 bg-primary-600 rounded-lg flex items-center justify-center">
                <svg className="w-6 h-6 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                </svg>
              </div>
              <div>
                <h1 className="text-xl font-bold text-gray-900">Dashboard Analítico</h1>
                <p className="text-sm text-gray-600">Lambda Analytics</p>
              </div>
            </div>
            <div className="flex items-center gap-3">
              <button
                onClick={handleRefresh}
                className="px-4 py-2 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200 transition-colors flex items-center gap-2"
              >
                <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                </svg>
                <span className="hidden sm:inline">Actualizar</span>
              </button>
              <button
                onClick={handleLogout}
                className="px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 transition-colors flex items-center gap-2"
              >
                <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1" />
                </svg>
                <span className="hidden sm:inline">Salir</span>
              </button>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {summaryError && (
          <ErrorMessage message={summaryError} onRetry={refetchSummary} />
        )}

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <KPICard
            title="Proyectos Activos"
            value={summaryLoading ? '-' : formatNumber(summary?.total_active_projects || 0)}
            loading={summaryLoading}
            icon={
              <svg className="w-8 h-8 text-primary-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
              </svg>
            }
          />
          <KPICard
            title="Avance Promedio"
            value={summaryLoading ? '-' : formatPercentage(summary?.average_progress || 0)}
            loading={summaryLoading}
            icon={
              <svg className="w-8 h-8 text-primary-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6" />
              </svg>
            }
          />
          <KPICard
            title="Rendimiento Promedio"
            value={summaryLoading ? '-' : formatPercentage(summary?.average_performance ?? summary?.average_progress ?? 0)}
            loading={summaryLoading}
            icon={
              <svg className="w-8 h-8 text-primary-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
              </svg>
            }
          />
          <KPICard
            title="Indicadores Críticos"
            value={summaryLoading ? '-' : formatNumber(summary?.total_critical_indicators || 0)}
            loading={summaryLoading}
            icon={
              <svg className="w-8 h-8 text-red-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
              </svg>
            }
          />
        </div>

        {/* Charts Section - Responsive Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-2 xl:grid-cols-3 gap-6 mb-8">
          {/* Performance Bar Chart */}
          <div className="lg:col-span-2 xl:col-span-2">
            <PerformanceChart projects={summary?.top_projects || []} loading={summaryLoading} />
          </div>
          
          {/* Progress Doughnut Chart */}
          <div className="lg:col-span-1 xl:col-span-1">
            <ProgressChart 
              progress={summary?.average_progress || 0} 
              title="Avance General"
              loading={summaryLoading} 
            />
          </div>
        </div>

        {/* Timeline and Critical Indicators */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
          <div className="lg:col-span-2">
            <TimelineChart projects={projects} loading={projectsLoading} />
          </div>
          <div>
            <CriticalIndicators indicators={summary?.critical_indicators || []} loading={summaryLoading} />
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-md">
          <div className="p-6 border-b border-gray-200">
            <h2 className="text-xl font-bold text-gray-900">Proyectos</h2>
          </div>
          <div className="p-6">
            <Filters onFilterChange={handleFilterChange} onReset={handleReset} />
            {projectsError && (
              <ErrorMessage message={projectsError} onRetry={refetchProjects} />
            )}
            <ProjectsList
              projects={projects}
              loading={projectsLoading}
              onSort={handleSort}
              currentSort={sortConfig}
            />
          </div>
        </div>
      </main>
    </div>
  );
};

export default Dashboard;