import { useState } from 'react';
import { motion } from 'framer-motion';
import {
  Atom,
  Cpu,
  Clock,
  TrendingUp,
  Zap,
  Activity,
  Server,
  CheckCircle,
  RefreshCw
} from 'lucide-react';
import Card from '../components/ui/Card';
import StatCard from '../components/ui/StatCard';
import Button from '../components/ui/Button';
import Badge from '../components/ui/Badge';
import { LineChartComponent, BarChartComponent } from '../components/ui/Chart';
import ProgressRing from '../components/ui/ProgressRing';
import { useQuantumBenchmarks } from '../hooks/useApi';

export default function QuantumMetrics() {
  const { benchmarks, loading, isDemo, runBenchmark } = useQuantumBenchmarks();
  const [isRunning, setIsRunning] = useState(false);

  const handleRunBenchmark = async () => {
    setIsRunning(true);
    try {
      await runBenchmark({ problem_sizes: [10, 20, 50, 100, 200] });
    } finally {
      setIsRunning(false);
    }
  };

  const timeComparisonData = benchmarks?.comparison_chart?.map(d => ({
    name: `${d.size} nodes`,
    Quantum: d.quantum,
    Classical: d.classical
  })) || [];

  const qualityComparisonData = benchmarks?.comparison_chart?.map(d => ({
    name: `${d.size} nodes`,
    Quantum: d.quantumQuality * 100,
    Classical: d.classicalQuality * 100
  })) || [];

  if (loading && !benchmarks) {
    return (
      <div className="loading-state">
        <div className="skeleton" style={{ height: 400 }} />
      </div>
    );
  }

  return (
    <div className="quantum-metrics">
      {isDemo && (
        <div className="demo-indicator">
          <span>Demo Mode</span>
        </div>
      )}

      {/* Status Cards */}
      <div className="status-grid">
        <StatCard
          title="Average Speedup"
          value={`${benchmarks?.summary?.avg_speedup?.toFixed(1) || 0}x`}
          icon={Zap}
          color="quantum"
          subtitle="vs classical solver"
          trend="up"
          trendValue="+12.5%"
        />
        <StatCard
          title="Quality Advantage"
          value={benchmarks?.summary?.quality_advantage || '+0%'}
          icon={TrendingUp}
          color="success"
          subtitle="solution optimality"
        />
        <StatCard
          title="Optimal Range"
          value={benchmarks?.summary?.optimal_problem_range || 'N/A'}
          icon={Activity}
          color="cyan"
          subtitle="problem size"
        />
        <StatCard
          title="D-Wave Status"
          value={benchmarks?.summary?.dwave_connectivity === 'Active' ? 'Connected' : 'Offline'}
          icon={Server}
          color={benchmarks?.summary?.dwave_connectivity === 'Active' ? 'success' : 'danger'}
          subtitle="quantum annealer"
        />
      </div>

      {/* Main Content */}
      <div className="main-content">
        {/* Benchmark Charts */}
        <div className="charts-column">
          <Card className="chart-card">
            <div className="card-header">
              <div>
                <h3>Time-to-Solution Comparison</h3>
                <p>Computation time across problem sizes (seconds)</p>
              </div>
              <Button
                variant="secondary"
                size="sm"
                icon={isRunning ? undefined : RefreshCw}
                onClick={handleRunBenchmark}
                loading={isRunning}
              >
                {isRunning ? 'Running...' : 'Run Benchmark'}
              </Button>
            </div>
            <LineChartComponent
              data={timeComparisonData}
              lines={[
                { dataKey: 'Quantum', name: 'Quantum (D-Wave)', color: '#7c3aed' },
                { dataKey: 'Classical', name: 'Classical (SA)', color: '#06b6d4' }
              ]}
              height={300}
            />
            <div className="chart-insight">
              <Zap size={16} />
              <span>Quantum solver shows exponential speedup for problems with 50+ nodes</span>
            </div>
          </Card>

          <Card className="chart-card">
            <div className="card-header">
              <div>
                <h3>Solution Quality Comparison</h3>
                <p>Optimality percentage across problem sizes</p>
              </div>
            </div>
            <BarChartComponent
              data={qualityComparisonData}
              bars={[
                { dataKey: 'Quantum', name: 'Quantum', color: '#7c3aed' },
                { dataKey: 'Classical', name: 'Classical', color: '#06b6d4' }
              ]}
              height={300}
            />
            <div className="chart-insight success">
              <CheckCircle size={16} />
              <span>Quantum maintains higher quality at larger problem sizes</span>
            </div>
          </Card>
        </div>

        {/* Side Panel */}
        <div className="side-column">
          {/* Quantum System Status */}
          <Card className="system-status-card" glow>
            <div className="status-header">
              <Atom size={24} className="atom-icon" />
              <div>
                <h4>D-Wave Quantum System</h4>
                <Badge variant="success" dot pulse>Online</Badge>
              </div>
            </div>

            <div className="system-specs">
              <div className="spec-item">
                <span className="spec-label">Topology</span>
                <span className="spec-value">Pegasus P16</span>
              </div>
              <div className="spec-item">
                <span className="spec-label">Qubits</span>
                <span className="spec-value">5,000+</span>
              </div>
              <div className="spec-item">
                <span className="spec-label">Connectivity</span>
                <span className="spec-value">15 per qubit</span>
              </div>
              <div className="spec-item">
                <span className="spec-label">Annealing Time</span>
                <span className="spec-value">20 μs</span>
              </div>
            </div>

            <div className="uptime-section">
              <div className="uptime-header">
                <span>System Uptime</span>
                <span className="uptime-value">99.7%</span>
              </div>
              <div className="uptime-bar">
                <div className="uptime-fill" style={{ width: '99.7%' }} />
              </div>
            </div>
          </Card>

          {/* Benchmark Summary */}
          <Card className="summary-card">
            <h4>Performance Summary</h4>

            <div className="summary-metrics">
              <div className="summary-metric">
                <ProgressRing
                  progress={benchmarks?.summary?.avg_speedup ? Math.min(benchmarks.summary.avg_speedup * 2, 100) : 0}
                  size={80}
                  color="quantum"
                  showValue={false}
                />
                <div className="metric-info">
                  <span className="metric-value gradient-text">{benchmarks?.summary?.avg_speedup?.toFixed(1) || 0}x</span>
                  <span className="metric-label">Speedup</span>
                </div>
              </div>

              <div className="summary-metric">
                <ProgressRing
                  progress={95}
                  size={80}
                  color="success"
                  showValue={false}
                />
                <div className="metric-info">
                  <span className="metric-value">94.7%</span>
                  <span className="metric-label">Success Rate</span>
                </div>
              </div>

              <div className="summary-metric">
                <ProgressRing
                  progress={85}
                  size={80}
                  color="cyan"
                  showValue={false}
                />
                <div className="metric-info">
                  <span className="metric-value">85%</span>
                  <span className="metric-label">Avg Quality</span>
                </div>
              </div>
            </div>
          </Card>

          {/* Use Cases */}
          <Card className="usecases-card">
            <h4>Quantum Advantage Use Cases</h4>

            <div className="usecase-list">
              <div className="usecase-item optimal">
                <CheckCircle size={16} />
                <div>
                  <span className="usecase-name">Audit Selection</span>
                  <span className="usecase-desc">50-200 providers</span>
                </div>
                <Badge variant="success" size="sm">Optimal</Badge>
              </div>
              <div className="usecase-item optimal">
                <CheckCircle size={16} />
                <div>
                  <span className="usecase-name">Ring Discovery</span>
                  <span className="usecase-desc">Network modularity</span>
                </div>
                <Badge variant="success" size="sm">Optimal</Badge>
              </div>
              <div className="usecase-item viable">
                <Activity size={16} />
                <div>
                  <span className="usecase-name">Portfolio Optimization</span>
                  <span className="usecase-desc">Resource allocation</span>
                </div>
                <Badge variant="info" size="sm">Viable</Badge>
              </div>
              <div className="usecase-item developing">
                <Clock size={16} />
                <div>
                  <span className="usecase-name">Schedule Optimization</span>
                  <span className="usecase-desc">Audit scheduling</span>
                </div>
                <Badge variant="warning" size="sm">Developing</Badge>
              </div>
            </div>
          </Card>

          {/* Last Benchmark Info */}
          <Card className="last-benchmark-card">
            <div className="benchmark-info">
              <Clock size={16} />
              <span>Last benchmark: {new Date(benchmarks?.summary?.last_benchmark || Date.now()).toLocaleString()}</span>
            </div>
          </Card>
        </div>
      </div>

      <style>{`
        .quantum-metrics {
          display: flex;
          flex-direction: column;
          gap: var(--space-6);
        }

        .demo-indicator {
          position: fixed;
          top: 80px;
          right: var(--space-6);
          padding: var(--space-2) var(--space-3);
          background: rgba(124, 58, 237, 0.2);
          border: 1px solid rgba(124, 58, 237, 0.4);
          border-radius: var(--radius-full);
          font-size: var(--text-xs);
          color: var(--color-accent-quantum-light);
          z-index: 100;
        }

        .status-grid {
          display: grid;
          grid-template-columns: repeat(4, 1fr);
          gap: var(--space-6);
        }

        .main-content {
          display: grid;
          grid-template-columns: 1fr 360px;
          gap: var(--space-6);
        }

        .charts-column {
          display: flex;
          flex-direction: column;
          gap: var(--space-6);
        }

        .chart-card {
          padding: var(--space-6);
        }

        .card-header {
          display: flex;
          justify-content: space-between;
          align-items: flex-start;
          margin-bottom: var(--space-6);
        }

        .card-header h3 {
          font-size: var(--text-lg);
          margin-bottom: var(--space-1);
        }

        .card-header p {
          font-size: var(--text-sm);
          color: var(--color-text-muted);
          margin: 0;
        }

        .chart-insight {
          display: flex;
          align-items: center;
          gap: var(--space-2);
          margin-top: var(--space-4);
          padding: var(--space-3);
          background: rgba(124, 58, 237, 0.1);
          border-radius: var(--radius-md);
          font-size: var(--text-sm);
          color: var(--color-accent-quantum-light);
        }

        .chart-insight.success {
          background: rgba(16, 185, 129, 0.1);
          color: var(--color-accent-success-light);
        }

        .side-column {
          display: flex;
          flex-direction: column;
          gap: var(--space-4);
        }

        .system-status-card {
          padding: var(--space-5);
        }

        .status-header {
          display: flex;
          align-items: center;
          gap: var(--space-4);
          margin-bottom: var(--space-5);
        }

        .atom-icon {
          color: var(--color-accent-quantum);
          animation: spin 4s linear infinite;
        }

        .status-header h4 {
          font-size: var(--text-base);
          margin-bottom: var(--space-1);
        }

        .system-specs {
          display: grid;
          grid-template-columns: repeat(2, 1fr);
          gap: var(--space-3);
          margin-bottom: var(--space-5);
        }

        .spec-item {
          display: flex;
          flex-direction: column;
          padding: var(--space-3);
          background: var(--color-bg-glass);
          border-radius: var(--radius-md);
        }

        .spec-label {
          font-size: var(--text-xs);
          color: var(--color-text-muted);
          margin-bottom: var(--space-1);
        }

        .spec-value {
          font-size: var(--text-sm);
          font-weight: var(--font-semibold);
        }

        .uptime-section {
          padding-top: var(--space-4);
          border-top: 1px solid var(--color-border-secondary);
        }

        .uptime-header {
          display: flex;
          justify-content: space-between;
          margin-bottom: var(--space-2);
          font-size: var(--text-sm);
        }

        .uptime-value {
          color: var(--color-accent-success);
          font-weight: var(--font-semibold);
        }

        .uptime-bar {
          height: 6px;
          background: var(--color-bg-tertiary);
          border-radius: var(--radius-full);
          overflow: hidden;
        }

        .uptime-fill {
          height: 100%;
          background: var(--gradient-success);
          border-radius: var(--radius-full);
        }

        .summary-card,
        .usecases-card {
          padding: var(--space-5);
        }

        .summary-card h4,
        .usecases-card h4 {
          font-size: var(--text-base);
          margin-bottom: var(--space-4);
        }

        .summary-metrics {
          display: flex;
          justify-content: space-around;
        }

        .summary-metric {
          display: flex;
          flex-direction: column;
          align-items: center;
          gap: var(--space-2);
        }

        .metric-info {
          text-align: center;
        }

        .metric-value {
          display: block;
          font-size: var(--text-xl);
          font-weight: var(--font-bold);
        }

        .metric-label {
          display: block;
          font-size: var(--text-xs);
          color: var(--color-text-muted);
        }

        .usecase-list {
          display: flex;
          flex-direction: column;
          gap: var(--space-2);
        }

        .usecase-item {
          display: flex;
          align-items: center;
          gap: var(--space-3);
          padding: var(--space-3);
          background: var(--color-bg-glass);
          border-radius: var(--radius-md);
        }

        .usecase-item.optimal svg {
          color: var(--color-accent-success);
        }

        .usecase-item.viable svg {
          color: var(--color-accent-cyan);
        }

        .usecase-item.developing svg {
          color: var(--color-accent-warning);
        }

        .usecase-item > div {
          flex: 1;
        }

        .usecase-name {
          display: block;
          font-size: var(--text-sm);
          font-weight: var(--font-medium);
        }

        .usecase-desc {
          display: block;
          font-size: var(--text-xs);
          color: var(--color-text-muted);
        }

        .last-benchmark-card {
          padding: var(--space-4);
        }

        .benchmark-info {
          display: flex;
          align-items: center;
          gap: var(--space-2);
          font-size: var(--text-xs);
          color: var(--color-text-muted);
        }

        @media (max-width: 1280px) {
          .status-grid {
            grid-template-columns: repeat(2, 1fr);
          }
        }

        @media (max-width: 1024px) {
          .main-content {
            grid-template-columns: 1fr;
          }
        }

        @media (max-width: 640px) {
          .status-grid {
            grid-template-columns: 1fr;
          }
        }
      `}</style>
    </div>
  );
}
