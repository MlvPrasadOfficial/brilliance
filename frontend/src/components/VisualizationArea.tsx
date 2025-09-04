import React, { useEffect, useRef, useState } from 'react';
import { BarChart3, LineChart, PieChart, Activity } from 'lucide-react';
import * as d3 from 'd3';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  ArcElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js';
import { Line, Bar, Pie } from 'react-chartjs-2';

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  ArcElement,
  Title,
  Tooltip,
  Legend
);

interface ChartData {
  type: 'line' | 'bar' | 'pie' | 'd3';
  data: any;
  options?: any;
}

const VisualizationArea: React.FC = () => {
  const [chartData, setChartData] = useState<ChartData | null>(null);
  const [activeChart, setActiveChart] = useState<'line' | 'bar' | 'pie' | 'd3'>('line');
  const d3Container = useRef<HTMLDivElement>(null);

  useEffect(() => {
    // Sample data for demonstration
    const sampleData = {
      line: {
        labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
        datasets: [
          {
            label: 'Dataset 1',
            data: [65, 59, 80, 81, 56, 55],
            borderColor: 'rgb(59, 130, 246)',
            backgroundColor: 'rgba(59, 130, 246, 0.1)',
            tension: 0.4,
          },
          {
            label: 'Dataset 2',
            data: [45, 69, 70, 91, 46, 65],
            borderColor: 'rgb(168, 85, 247)',
            backgroundColor: 'rgba(168, 85, 247, 0.1)',
            tension: 0.4,
          },
        ],
      },
      bar: {
        labels: ['Category A', 'Category B', 'Category C', 'Category D', 'Category E'],
        datasets: [
          {
            label: 'Values',
            data: [12, 19, 3, 5, 2],
            backgroundColor: [
              'rgba(59, 130, 246, 0.5)',
              'rgba(168, 85, 247, 0.5)',
              'rgba(34, 197, 94, 0.5)',
              'rgba(251, 146, 60, 0.5)',
              'rgba(239, 68, 68, 0.5)',
            ],
            borderColor: [
              'rgb(59, 130, 246)',
              'rgb(168, 85, 247)',
              'rgb(34, 197, 94)',
              'rgb(251, 146, 60)',
              'rgb(239, 68, 68)',
            ],
            borderWidth: 1,
          },
        ],
      },
      pie: {
        labels: ['Red', 'Blue', 'Yellow', 'Green', 'Purple'],
        datasets: [
          {
            label: 'Distribution',
            data: [12, 19, 3, 5, 2],
            backgroundColor: [
              'rgba(239, 68, 68, 0.5)',
              'rgba(59, 130, 246, 0.5)',
              'rgba(251, 191, 36, 0.5)',
              'rgba(34, 197, 94, 0.5)',
              'rgba(168, 85, 247, 0.5)',
            ],
            borderColor: [
              'rgb(239, 68, 68)',
              'rgb(59, 130, 246)',
              'rgb(251, 191, 36)',
              'rgb(34, 197, 94)',
              'rgb(168, 85, 247)',
            ],
            borderWidth: 1,
          },
        ],
      },
    };

    setChartData({
      type: activeChart,
      data: sampleData[activeChart === 'd3' ? 'line' : activeChart],
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            display: true,
            labels: {
              color: 'rgba(255, 255, 255, 0.8)',
            },
          },
          title: {
            display: false,
          },
        },
        scales: activeChart !== 'pie' ? {
          x: {
            ticks: { color: 'rgba(255, 255, 255, 0.6)' },
            grid: { color: 'rgba(255, 255, 255, 0.1)' },
          },
          y: {
            ticks: { color: 'rgba(255, 255, 255, 0.6)' },
            grid: { color: 'rgba(255, 255, 255, 0.1)' },
          },
        } : {},
      },
    });
  }, [activeChart]);

  useEffect(() => {
    if (activeChart === 'd3' && d3Container.current && chartData) {
      renderD3Chart();
    }
  }, [activeChart, chartData]);

  const renderD3Chart = () => {
    if (!d3Container.current) return;

    // Clear previous chart
    d3.select(d3Container.current).selectAll('*').remove();

    const margin = { top: 20, right: 30, bottom: 40, left: 50 };
    const width = d3Container.current.clientWidth - margin.left - margin.right;
    const height = 300 - margin.top - margin.bottom;

    const svg = d3
      .select(d3Container.current)
      .append('svg')
      .attr('width', width + margin.left + margin.right)
      .attr('height', height + margin.top + margin.bottom)
      .append('g')
      .attr('transform', `translate(${margin.left},${margin.top})`);

    // Sample D3 visualization
    const data = Array.from({ length: 50 }, () => ({
      x: Math.random() * 100,
      y: Math.random() * 100,
      r: Math.random() * 20 + 5,
    }));

    const x = d3.scaleLinear().domain([0, 100]).range([0, width]);
    const y = d3.scaleLinear().domain([0, 100]).range([height, 0]);

    svg
      .selectAll('circle')
      .data(data)
      .enter()
      .append('circle')
      .attr('cx', (d) => x(d.x))
      .attr('cy', (d) => y(d.y))
      .attr('r', (d) => d.r)
      .style('fill', () => d3.schemeCategory10[Math.floor(Math.random() * 10)])
      .style('opacity', 0.7);

    // Add axes
    svg
      .append('g')
      .attr('transform', `translate(0,${height})`)
      .call(d3.axisBottom(x))
      .style('color', 'rgba(255, 255, 255, 0.6)');

    svg
      .append('g')
      .call(d3.axisLeft(y))
      .style('color', 'rgba(255, 255, 255, 0.6)');
  };

  return (
    <div className="glass-card p-6 w-full">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center">
          <BarChart3 className="w-6 h-6 text-cyan-400 mr-2" />
          <h2 className="text-xl font-semibold">Data Visualization</h2>
        </div>
        <div className="flex space-x-2">
          <button
            onClick={() => setActiveChart('line')}
            className={`p-2 rounded-lg transition-all ${
              activeChart === 'line' ? 'bg-blue-500/20 border border-blue-400/30' : 'glass-button'
            }`}
          >
            <LineChart className="w-5 h-5" />
          </button>
          <button
            onClick={() => setActiveChart('bar')}
            className={`p-2 rounded-lg transition-all ${
              activeChart === 'bar' ? 'bg-blue-500/20 border border-blue-400/30' : 'glass-button'
            }`}
          >
            <BarChart3 className="w-5 h-5" />
          </button>
          <button
            onClick={() => setActiveChart('pie')}
            className={`p-2 rounded-lg transition-all ${
              activeChart === 'pie' ? 'bg-blue-500/20 border border-blue-400/30' : 'glass-button'
            }`}
          >
            <PieChart className="w-5 h-5" />
          </button>
          <button
            onClick={() => setActiveChart('d3')}
            className={`p-2 rounded-lg transition-all ${
              activeChart === 'd3' ? 'bg-blue-500/20 border border-blue-400/30' : 'glass-button'
            }`}
          >
            <Activity className="w-5 h-5" />
          </button>
        </div>
      </div>

      <div className="h-[300px] relative">
        {chartData && activeChart !== 'd3' && (
          <>
            {activeChart === 'line' && <Line data={chartData.data} options={chartData.options} />}
            {activeChart === 'bar' && <Bar data={chartData.data} options={chartData.options} />}
            {activeChart === 'pie' && <Pie data={chartData.data} options={chartData.options} />}
          </>
        )}
        {activeChart === 'd3' && (
          <div ref={d3Container} className="w-full h-full" />
        )}
      </div>
    </div>
  );
};

export default VisualizationArea;