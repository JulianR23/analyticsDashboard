import { useEffect, useRef } from 'react';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js';
import { Bar } from 'react-chartjs-2';
import Card from '../common/Card';

ChartJS.register(CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend);

const PerformanceChart = ({ projects = [], loading }) => {
  const topProjects = projects.slice(0, 5);

  const chartData = {
    labels: topProjects.map((p) => p.name.substring(0, 20) + (p.name.length > 20 ? '...' : '')),
    datasets: [
      {
        label: 'Rendimiento (%)',
        data: topProjects.map((p) => p.performance),
        backgroundColor: topProjects.map((p) => {
          if (p.performance >= 90) return 'rgba(34, 197, 94, 0.8)';
          if (p.performance >= 70) return 'rgba(59, 130, 246, 0.8)';
          if (p.performance >= 50) return 'rgba(251, 191, 36, 0.8)';
          return 'rgba(239, 68, 68, 0.8)';
        }),
        borderColor: topProjects.map((p) => {
          if (p.performance >= 90) return 'rgb(34, 197, 94)';
          if (p.performance >= 70) return 'rgb(59, 130, 246)';
          if (p.performance >= 50) return 'rgb(251, 191, 36)';
          return 'rgb(239, 68, 68)';
        }),
        borderWidth: 2,
      },
    ],
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        display: false,
      },
      title: {
        display: false,
      },
      tooltip: {
        backgroundColor: 'rgba(0, 0, 0, 0.8)',
        padding: 12,
        bodyFont: {
          size: 14,
        },
        callbacks: {
          label: (context) => `Rendimiento: ${context.parsed.y.toFixed(1)}%`,
        },
      },
    },
    scales: {
      y: {
        beginAtZero: true,
        max: 100,
        ticks: {
          callback: (value) => `${value}%`,
        },
        grid: {
          color: 'rgba(0, 0, 0, 0.05)',
        },
      },
      x: {
        grid: {
          display: false,
        },
      },
    },
  };

  if (loading) {
    return (
      <Card className="animate-pulse">
        <div className="h-4 bg-gray-200 rounded w-1/4 mb-4"></div>
        <div className="h-64 bg-gray-200 rounded"></div>
      </Card>
    );
  }

  return (
    <Card>
      <h3 className="text-lg font-semibold text-gray-900 mb-4">Top 5 Proyectos por Rendimiento</h3>
      <div style={{ height: '300px' }}>
        {topProjects.length > 0 ? (
          <Bar data={chartData} options={options} />
        ) : (
          <div className="flex items-center justify-center h-full text-gray-500">
            No hay datos disponibles
          </div>
        )}
      </div>
    </Card>
  );
};

export default PerformanceChart;