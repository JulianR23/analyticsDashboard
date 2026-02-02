import { Doughnut } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  ArcElement,
  Tooltip,
  Legend,
} from 'chart.js';
import Card from '../common/Card';

ChartJS.register(ArcElement, Tooltip, Legend);

const ProgressChart = ({ progress = 0, title = 'Avance General', loading = false }) => {
  const value = Math.max(0, Math.min(100, Number(progress || 0)));

  const data = {
    labels: ['Completado', 'Restante'],
    datasets: [
      {
        data: [value, 100 - value],
        backgroundColor: ['rgba(59,130,246,0.9)', 'rgba(229,231,235,0.9)'],
        borderWidth: 0,
      },
    ],
  };

  const options = {
    cutout: '75%',
    plugins: {
      legend: { display: false },
      tooltip: { enabled: true },
    },
    maintainAspectRatio: false,
  };

  if (loading) {
    return (
      <Card className="animate-pulse">
        <div className="h-4 bg-gray-200 rounded w-1/4 mb-4"></div>
        <div className="h-48 bg-gray-200 rounded"></div>
      </Card>
    );
  }

  return (
    <Card>
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold text-gray-900">{title}</h3>
      </div>
      <div className="flex items-center justify-center" style={{ height: 220 }}>
        <div className="relative w-40 h-40">
          <Doughnut data={data} options={options} />
          <div className="absolute inset-0 flex items-center justify-center pointer-events-none">
            <div className="text-center">
              <div className="text-2xl font-bold text-gray-900">{value}%</div>
              <div className="text-xs text-gray-500">Completado</div>
            </div>
          </div>
        </div>
      </div>
    </Card>
  );
};

export default ProgressChart;