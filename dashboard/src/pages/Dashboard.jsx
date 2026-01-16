import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import {
  FileText,
  AlertTriangle,
  IndianRupee,
  Target,
  Atom,
  TrendingUp,
  Clock,
  Zap
} from 'lucide-react';
import Card from '../components/ui/Card';
import StatCard from '../components/ui/StatCard';
import Badge from '../components/ui/Badge';
import { LineChartComponent, PieChartComponent, AreaChartComponent } from '../components/ui/Chart';
import ProgressRing from '../components/ui/ProgressRing';
import { useDashboardData } from '../hooks/useApi';
import { formatCurrency, formatNumber } from '../data/mockData';

export default function Dashboard() {
  const { data, loading, isDemo } = useDashboardData();
  const [quantumStatus, setQuantumStatus] = useState({ connected: true, solving: false });

  // Simulate quantum activity
  useEffect(() => {
    const interval = setInterval(() => {
      setQuantumStatus(prev => ({
        ...prev,
        solving: Math.random() > 0.7
      }));
    }, 3000);
    return () => clearInterval(interval);
  }, []);

  if (loading) {
    return (
      <div className="dashboard-loading">
        <div className="loading-grid">
          {[...Array(4)].map((_, i) => (
            <div key={i} className="skeleton stat-skeleton" />
          ))}
        </div>
        <div className="loading-charts">
          <div className="skeleton chart-skeleton" />
          <div className="skeleton chart-skeleton small" />
        </div>
        <style>{`
          .dashboard-loading { padding: var(--space-6); }
          .loading-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: var(--space-6); margin-bottom: var(--space-6); }
          .stat-skeleton { height: 120px; border-radius: var(--radius-xl); }
          .loading-charts { display: grid; grid-template-columns: 2fr 1fr; gap: var(--space-6); }
          .chart-skeleton { height: 350px; border-radius: var(--radius-xl); }
          .chart-skeleton.small { height: 350px; }
          @media (max-width: 1024px) {
            .loading-grid { grid-template-columns: repeat(2, 1fr); }
            .loading-charts { grid-template-columns: 1fr; }
          }
        `}</style>
      </div>
    );
  }

  const kpis = data?.kpis || {};

  return (
    <div className="dashboard">
      {isDemo && (
        <motion.div
          className="demo-banner"
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
        >
          <Zap size={16} />
          <span>Demo Mode - Displaying simulated data. Connect FastAPI backend for live data.</span>
        </motion.div>
      )}

      {/* KPI Cards */}
      <div className="kpi-grid">
        <StatCard
          title="Claims Processed"
          value={formatNumber(kpis.claimsProcessed?.value || 0)}
          icon={FileText}
          trend={kpis.claimsProcessed?.trend}
          trendValue={kpis.claimsProcessed?.trendValue}
          color="quantum"
          subtitle="Last 30 days"
        />
        <StatCard
          title="Fraud Detected"
          value={formatNumber(kpis.fraudDetected?.value || 0)}
          icon={AlertTriangle}
          trend={kpis.fraudDetected?.trend}
          trendValue={kpis.fraudDetected?.trendValue}
          color="danger"
          subtitle="Flagged claims"
        />
        <StatCard
          title="Recovery Amount"
          value={formatCurrency(kpis.recoveryAmount?.value || 0)}
          icon={IndianRupee}
          trend={kpis.recoveryAmount?.trend}
          trendValue={kpis.recoveryAmount?.trendValue}
          color="success"
          subtitle="Potential savings"
        />
        <StatCard
          title="Audit Hit Rate"
          value={`${kpis.auditHitRate?.value || 0}%`}
          icon={Target}
          trend={kpis.auditHitRate?.trend}
          trendValue={kpis.auditHitRate?.trendValue}
          color="cyan"
          subtitle="Confirmed fraud ratio"
        />
      </div>

      {/* Main Charts Section */}
      <div className="charts-section">
        <Card className="trend-chart-card">
          <div className="card-header">
            <div>
              <h3>Fraud Detection Trend</h3>
              <p>Monthly claims and fraud detection over time</p>
            </div>
            <div className="chart-legend">
              <span className="legend-item"><span className="dot quantum"></span>Claims</span>
              <span className="legend-item"><span className="dot danger"></span>Fraud Detected</span>
            </div>
          </div>
          <AreaChartComponent
            data={data?.trendData || []}
            areas={[
              { dataKey: 'claims', name: 'Claims', color: '#7c3aed' },
              { dataKey: 'fraud', name: 'Fraud', color: '#ef4444' }
            ]}
            height={280}
          />
        </Card>

        <Card className="distribution-card">
          <div className="card-header">
            <div>
              <h3>Risk Distribution</h3>
              <p>Claims by risk tier</p>
            </div>
          </div>
          <PieChartComponent
            data={data?.riskDistribution || []}
            height={280}
            innerRadius={50}
            showLabels={false}
          />
        </Card>
      </div>

      {/* Bottom Section */}
      <div className="bottom-section">
        {/* Recent Alerts */}
        <Card className="alerts-card">
          <div className="card-header">
            <div>
              <h3>Recent Alerts</h3>
              <p>Latest fraud detection notifications</p>
            </div>
            <button className="view-all-btn">View All</button>
          </div>
          <div className="alerts-list">
            {(data?.recentAlerts || []).map((alert, index) => (
              <motion.div
                key={alert.id}
                className="alert-item"
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: index * 0.1 }}
              >
                <div className={`alert-indicator ${alert.type}`} />
                <div className="alert-content">
                  <p className="alert-message">{alert.message}</p>
                  <div className="alert-meta">
                    <Clock size={12} />
                    <span>{alert.time}</span>
                    {alert.provider && <Badge variant={alert.type} size="sm">{alert.provider}</Badge>}
                    {alert.claim && <Badge variant={alert.type} size="sm">{alert.claim}</Badge>}
                  </div>
                </div>
              </motion.div>
            ))}
          </div>
        </Card>

        {/* Quantum Status Panel */}
        <Card className="quantum-status-card" glow={quantumStatus.solving}>
          <div className="card-header">
            <div>
              <h3>Quantum Solver Status</h3>
              <p>D-Wave quantum annealer</p>
            </div>
            <Badge
              variant={quantumStatus.connected ? 'success' : 'danger'}
              dot
              pulse={quantumStatus.connected}
            >
              {quantumStatus.connected ? 'Connected' : 'Disconnected'}
            </Badge>
          </div>

          <div className="quantum-metrics">
            <div className="quantum-ring">
              <ProgressRing
                progress={quantumStatus.solving ? 67 : 100}
                size={140}
                color="quantum"
                label={quantumStatus.solving ? 'Solving' : 'Ready'}
                sublabel={quantumStatus.solving ? 'QUBO Problem' : 'Idle'}
              />
            </div>

            <div className="quantum-stats">
              <div className="quantum-stat">
                <span className="stat-label">Avg. Solve Time</span>
                <span className="stat-value">2.34s</span>
              </div>
              <div className="quantum-stat">
                <span className="stat-label">Problems Solved</span>
                <span className="stat-value">1,247</span>
              </div>
              <div className="quantum-stat">
                <span className="stat-label">Success Rate</span>
                <span className="stat-value">94.7%</span>
              </div>
              <div className="quantum-stat">
                <span className="stat-label">Speedup vs Classical</span>
                <span className="stat-value gradient-text">47.3x</span>
              </div>
            </div>
          </div>

          <div className="quantum-indicator">
            <Atom size={20} className={quantumStatus.solving ? 'spinning' : ''} />
            <span>{quantumStatus.solving ? 'Quantum annealing in progress...' : 'System ready for optimization'}</span>
          </div>
        </Card>
      </div>

      <style>{`
        .dashboard {
          display: flex;
          flex-direction: column;
          gap: var(--space-6);
        }

        .demo-banner {
          display: flex;
          align-items: center;
          gap: var(--space-2);
          padding: var(--space-3) var(--space-4);
          background: rgba(124, 58, 237, 0.1);
          border: 1px solid rgba(124, 58, 237, 0.3);
          border-radius: var(--radius-lg);
          color: var(--color-accent-quantum-light);
          font-size: var(--text-sm);
        }

        .kpi-grid {
          display: grid;
          grid-template-columns: repeat(4, 1fr);
          gap: var(--space-6);
        }

        .charts-section {
          display: grid;
          grid-template-columns: 2fr 1fr;
          gap: var(--space-6);
        }

        .trend-chart-card,
        .distribution-card,
        .alerts-card,
        .quantum-status-card {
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

        .chart-legend {
          display: flex;
          gap: var(--space-4);
        }

        .legend-item {
          display: flex;
          align-items: center;
          gap: var(--space-2);
          font-size: var(--text-xs);
          color: var(--color-text-secondary);
        }

        .legend-item .dot {
          width: 8px;
          height: 8px;
          border-radius: 50%;
        }

        .legend-item .dot.quantum { background: var(--color-accent-quantum); }
        .legend-item .dot.danger { background: var(--color-accent-danger); }

        .view-all-btn {
          background: var(--color-bg-glass);
          border: 1px solid var(--color-border-primary);
          color: var(--color-accent-quantum-light);
          padding: var(--space-2) var(--space-3);
          border-radius: var(--radius-md);
          font-size: var(--text-xs);
          cursor: pointer;
          transition: all var(--transition-fast);
        }

        .view-all-btn:hover {
          background: rgba(124, 58, 237, 0.1);
          border-color: var(--color-accent-quantum);
        }

        .bottom-section {
          display: grid;
          grid-template-columns: 1.5fr 1fr;
          gap: var(--space-6);
        }

        .alerts-list {
          display: flex;
          flex-direction: column;
          gap: var(--space-3);
        }

        .alert-item {
          display: flex;
          gap: var(--space-3);
          padding: var(--space-3);
          background: var(--color-bg-glass);
          border-radius: var(--radius-lg);
          transition: background var(--transition-fast);
        }

        .alert-item:hover {
          background: var(--color-bg-card-hover);
        }

        .alert-indicator {
          width: 4px;
          border-radius: var(--radius-full);
          flex-shrink: 0;
        }

        .alert-indicator.critical { background: var(--color-accent-danger); }
        .alert-indicator.high { background: var(--color-accent-warning); }
        .alert-indicator.medium { background: var(--color-accent-cyan); }
        .alert-indicator.low { background: var(--color-accent-success); }

        .alert-content {
          flex: 1;
          min-width: 0;
        }

        .alert-message {
          font-size: var(--text-sm);
          color: var(--color-text-primary);
          margin: 0 0 var(--space-2) 0;
        }

        .alert-meta {
          display: flex;
          align-items: center;
          gap: var(--space-2);
          font-size: var(--text-xs);
          color: var(--color-text-muted);
        }

        .quantum-metrics {
          display: flex;
          gap: var(--space-8);
          align-items: center;
          margin-bottom: var(--space-6);
        }

        .quantum-ring {
          flex-shrink: 0;
        }

        .quantum-stats {
          flex: 1;
          display: grid;
          grid-template-columns: repeat(2, 1fr);
          gap: var(--space-4);
        }

        .quantum-stat {
          display: flex;
          flex-direction: column;
          gap: var(--space-1);
        }

        .quantum-stat .stat-label {
          font-size: var(--text-xs);
          color: var(--color-text-muted);
        }

        .quantum-stat .stat-value {
          font-size: var(--text-lg);
          font-weight: var(--font-semibold);
          color: var(--color-text-primary);
        }

        .quantum-indicator {
          display: flex;
          align-items: center;
          gap: var(--space-3);
          padding: var(--space-3) var(--space-4);
          background: rgba(124, 58, 237, 0.1);
          border: 1px solid rgba(124, 58, 237, 0.2);
          border-radius: var(--radius-lg);
          color: var(--color-accent-quantum-light);
          font-size: var(--text-sm);
        }

        .quantum-indicator .spinning {
          animation: spin 2s linear infinite;
        }

        @media (max-width: 1280px) {
          .kpi-grid {
            grid-template-columns: repeat(2, 1fr);
          }
        }

        @media (max-width: 1024px) {
          .charts-section,
          .bottom-section {
            grid-template-columns: 1fr;
          }

          .quantum-metrics {
            flex-direction: column;
          }
        }

        @media (max-width: 640px) {
          .kpi-grid {
            grid-template-columns: 1fr;
          }
        }
      `}</style>
    </div>
  );
}
