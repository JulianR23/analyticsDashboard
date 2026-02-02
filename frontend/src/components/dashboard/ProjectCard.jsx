import {
  PROJECT_STATUS_LABELS,
  PROJECT_STATUS_COLORS,
} from '../../utils/constants';
import {
  formatCurrency,
  formatPercentage,
  formatDate,
  getPerformanceColor,
} from '../../utils/formatters';

const ProjectCard = ({ project }) => {
  return (
    <div className="bg-white rounded-lg shadow-md p-4 border border-gray-200 hover:shadow-lg transition-shadow">
      <div className="flex items-start justify-between mb-3">
        <div className="flex-1">
          <h4 className="text-lg font-semibold text-gray-900 mb-1">{project.name}</h4>
          <p className="text-sm text-gray-600">{project.client}</p>
        </div>
        <span className={`px-3 py-1 rounded-full text-xs font-medium whitespace-nowrap ${PROJECT_STATUS_COLORS[project.status]}`}>
          {PROJECT_STATUS_LABELS[project.status]}
        </span>
      </div>

      <div className="grid grid-cols-2 gap-3 mb-3">
        <div>
          <p className="text-xs text-gray-500 mb-1">Gerente</p>
          <p className="text-sm font-medium text-gray-900">{project.manager_name}</p>
        </div>
        <div>
          <p className="text-xs text-gray-500 mb-1">Presupuesto</p>
          <p className="text-sm font-medium text-gray-900">{formatCurrency(project.budget)}</p>
        </div>
      </div>

      <div className="mb-3">
        <div className="flex items-center justify-between mb-2">
          <span className="text-xs text-gray-500">Progreso</span>
          <span className="text-sm font-semibold text-gray-900">{formatPercentage(project.actual_progress)}</span>
        </div>
        <div className="w-full bg-gray-200 rounded-full h-2.5">
          <div
            className="bg-primary-600 h-2.5 rounded-full transition-all"
            style={{ width: `${Math.min(project.actual_progress, 100)}%` }}
          />
        </div>
      </div>

      <div className="flex items-center justify-between pt-3 border-t border-gray-100">
        <div>
          <p className="text-xs text-gray-500">Rendimiento</p>
          <p className={`text-lg font-bold ${getPerformanceColor(project.performance)}`}>
            {formatPercentage(project.performance)}
          </p>
        </div>
        <div className="text-right">
          <p className="text-xs text-gray-500">Fecha Fin</p>
          <p className="text-sm font-medium text-gray-900">{formatDate(project.end_date)}</p>
        </div>
      </div>
    </div>
  );
};

export default ProjectCard;