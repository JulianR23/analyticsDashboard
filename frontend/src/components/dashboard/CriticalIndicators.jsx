import Card from '../common/Card';
import EmptyState from '../common/EmptyState';

const CriticalIndicators = ({ indicators = [], loading }) => {
  if (loading) {
    return (
      <Card className="animate-pulse">
        <div className="h-4 bg-gray-200 rounded w-1/4 mb-4"></div>
        <div className="space-y-3">
          <div className="h-12 bg-gray-200 rounded"></div>
          <div className="h-12 bg-gray-200 rounded"></div>
          <div className="h-12 bg-gray-200 rounded"></div>
        </div>
      </Card>
    );
  }

  return (
    <Card>
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold text-gray-900">Indicadores Críticos</h3>
        <span className="px-3 py-1 bg-red-100 text-red-800 rounded-full text-sm font-medium">
          {indicators.length}
        </span>
      </div>
      {indicators.length === 0 ? (
        <EmptyState message="No hay indicadores críticos" />
      ) : (
        <div className="space-y-3">
          {indicators.map((indicator, index) => (
            <div
              key={index}
              className="flex items-start gap-3 p-3 bg-red-50 border border-red-200 rounded-lg"
            >
              <div className="flex-shrink-0 mt-1">
                <svg
                  className="w-5 h-5 text-red-600"
                  fill="none"
                  viewBox="0 0 24 24"
                  stroke="currentColor"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"
                  />
                </svg>
              </div>
              <div className="flex-1">
                <p className="text-sm font-medium text-red-900">{indicator.project_name}</p>
                <p className="text-xs text-red-700 mt-1">{indicator.description}</p>
                {indicator.value !== undefined && (
                  <p className="text-xs text-red-600 mt-1 font-medium">
                    Valor actual: {indicator.value}% (Umbral: {indicator.threshold}%)
                  </p>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </Card>
  );
};

export default CriticalIndicators;