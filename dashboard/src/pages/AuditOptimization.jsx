import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  Atom,
  Cpu,
  Play,
  Settings,
  CheckCircle,
  Clock,
  Target,
  TrendingUp,
  DollarSign,
  Zap,
  BarChart3
} from 'lucide-react';
import Card from '../components/ui/Card';
import Button from '../components/ui/Button';
import Badge from '../components/ui/Badge';
import Table from '../components/ui/Table';
import ProgressRing from '../components/ui/ProgressRing';
import { BarChartComponent } from '../components/ui/Chart';
import { useAuditOptimization } from '../hooks/useApi';
import { formatCurrency } from '../data/mockData';

export default function AuditOptimization() {
  const { results, loading, isDemo, runOptimization } = useAuditOptimization();

  const [params, setParams] = useState({
    budget: 2000000,
    max_audits: 10,
    solver: 'quantum'
  });

  const [isOptimizing, setIsOptimizing] = useState(false);
  const [progress, setProgress] = useState(0);

  const handleOptimize = async () => {
    setIsOptimizing(true);
    setProgress(0);

    // Simulate progress
    const progressInterval = setInterval(() => {
      setProgress(prev => {
        if (prev >= 95) {
          clearInterval(progressInterval);
          return prev;
        }
        return prev + Math.random() * 15;
      });
    }, 200);

    try {
      await runOptimization(params);
      setProgress(100);
    } finally {
      clearInterval(progressInterval);
      setTimeout(() => {
        setIsOptimizing(false);
        setProgress(0);
      }, 1000);
    }
  };

  const providerColumns = [
    {
      key: 'id',
      label: 'Provider ID',
      render: (value) => <span className="mono-text">{value}</span>
    },
    {
      key: 'name',
      label: 'Provider Name'
    },
    {
      key: 'risk_score',
      label: 'Risk Score',
      render: (value) => (
        <div className="score-display">
          <div className="mini-bar">
            <div
              className="mini-fill"
              style={{
                width: `${value * 100}%`,
                background: value > 0.7 ? 'var(--color-accent-danger)' :
                           value > 0.5 ? 'var(--color-accent-warning)' :
                           'var(--color-accent-quantum)'
              }}
            />
          </div>
          <span>{(value * 100).toFixed(0)}%</span>
        </div>
      )
    },
    {
      key: 'expected_recovery',
      label: 'Expected Recovery',
      render: (value) => <span className="money-value">{formatCurrency(value)}</span>
    },
    {
      key: 'audit_cost',
      label: 'Audit Cost',
      render: (value) => formatCurrency(value)
    }
  ];

  const comparisonData = results ? [
    { name: 'Quantum', time: results.comparison?.quantum?.time || 0, quality: (results.comparison?.quantum?.quality || 0) * 100 },
    { name: 'Classical', time: results.comparison?.classical?.time || 0, quality: (results.comparison?.classical?.quality || 0) * 100 }
  ] : [];

  return (
    <div className="audit-optimization">
      {isDemo && (
        <div className="demo-indicator">
          <span>Demo Mode</span>
        </div>
      )}

      <div className="optimization-layout">
        {/* Configuration Panel */}
        <Card className="config-panel">
          <div className="panel-header">
            <Settings size={20} />
            <h3>Optimization Parameters</h3>
          </div>

          <div className="config-form">
            {/* Budget Slider */}
            <div className="form-group">
              <label>Audit Budget</label>
              <div className="slider-container">
                <input
                  type="range"
                  min={500000}
                  max={5000000}
                  step={100000}
                  value={params.budget}
                  onChange={(e) => setParams(prev => ({ ...prev, budget: Number(e.target.value) }))}
                  className="slider"
                />
                <span className="slider-value">{formatCurrency(params.budget)}</span>
              </div>
            </div>

            {/* Max Audits Slider */}
            <div className="form-group">
              <label>Maximum Audits</label>
              <div className="slider-container">
                <input
                  type="range"
                  min={5}
                  max={50}
                  step={1}
                  value={params.max_audits}
                  onChange={(e) => setParams(prev => ({ ...prev, max_audits: Number(e.target.value) }))}
                  className="slider"
                />
                <span className="slider-value">{params.max_audits} providers</span>
              </div>
            </div>

            {/* Solver Selection */}
            <div className="form-group">
              <label>Solver Type</label>
              <div className="solver-options">
                <button
                  className={`solver-option ${params.solver === 'quantum' ? 'active' : ''}`}
                  onClick={() => setParams(prev => ({ ...prev, solver: 'quantum' }))}
                >
                  <Atom size={24} />
                  <span className="solver-name">Quantum</span>
                  <span className="solver-desc">D-Wave Annealer</span>
                </button>
                <button
                  className={`solver-option ${params.solver === 'classical' ? 'active' : ''}`}
                  onClick={() => setParams(prev => ({ ...prev, solver: 'classical' }))}
                >
                  <Cpu size={24} />
                  <span className="solver-name">Classical</span>
                  <span className="solver-desc">Simulated Annealing</span>
                </button>
              </div>
            </div>

            <Button
              variant="primary"
              size="lg"
              icon={isOptimizing ? undefined : Play}
              fullWidth
              onClick={handleOptimize}
              loading={isOptimizing}
              disabled={isOptimizing}
            >
              {isOptimizing ? 'Optimizing...' : 'Run Optimization'}
            </Button>
          </div>
        </Card>

        {/* Results Panel */}
        <div className="results-panel">
          {/* Optimization Progress */}
          <AnimatePresence>
            {isOptimizing && (
              <motion.div
                initial={{ opacity: 0, y: -20 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -20 }}
              >
                <Card className="progress-card" glow>
                  <div className="progress-content">
                    <ProgressRing
                      progress={progress}
                      size={120}
                      color="quantum"
                      label="Solving"
                      sublabel="QUBO Problem"
                    />
                    <div className="progress-info">
                      <h4>
                        <Atom size={20} className="spinning" />
                        Quantum Annealing in Progress
                      </h4>
                      <p>Finding optimal audit selection using {params.solver} solver...</p>
                      <div className="progress-steps">
                        <div className={`step ${progress > 0 ? 'complete' : ''}`}>
                          <CheckCircle size={14} />
                          <span>Building QUBO matrix</span>
                        </div>
                        <div className={`step ${progress > 30 ? 'complete' : ''}`}>
                          <CheckCircle size={14} />
                          <span>Embedding to Pegasus topology</span>
                        </div>
                        <div className={`step ${progress > 60 ? 'complete' : ''}`}>
                          <CheckCircle size={14} />
                          <span>Quantum annealing</span>
                        </div>
                        <div className={`step ${progress > 90 ? 'complete' : ''}`}>
                          <CheckCircle size={14} />
                          <span>Post-processing results</span>
                        </div>
                      </div>
                    </div>
                  </div>
                </Card>
              </motion.div>
            )}
          </AnimatePresence>

          {/* Results Summary */}
          {results && !isOptimizing && (
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
            >
              <Card className="results-summary">
                <div className="summary-header">
                  <div>
                    <h3>Optimization Results</h3>
                    <p>
                      <Badge variant={results.solver_type === 'quantum' ? 'quantum' : 'default'} size="sm">
                        {results.solver_type === 'quantum' ? 'Quantum Solver' : 'Classical Solver'}
                      </Badge>
                      <span className="compute-time">
                        <Clock size={14} />
                        {results.computation_time?.toFixed(2)}s
                      </span>
                    </p>
                  </div>
                  <Badge variant="success" size="lg">
                    <Zap size={14} />
                    Optimal Solution Found
                  </Badge>
                </div>

                <div className="metrics-grid">
                  <div className="metric-card">
                    <div className="metric-icon">
                      <Target size={24} />
                    </div>
                    <div className="metric-info">
                      <span className="metric-value">{results.selected_providers?.length || 0}</span>
                      <span className="metric-label">Providers Selected</span>
                    </div>
                  </div>
                  <div className="metric-card">
                    <div className="metric-icon success">
                      <DollarSign size={24} />
                    </div>
                    <div className="metric-info">
                      <span className="metric-value">{formatCurrency(results.total_expected_recovery || 0)}</span>
                      <span className="metric-label">Expected Recovery</span>
                    </div>
                  </div>
                  <div className="metric-card">
                    <div className="metric-icon cyan">
                      <TrendingUp size={24} />
                    </div>
                    <div className="metric-info">
                      <span className="metric-value">{((results.optimization_metrics?.objective_value || 0) * 100).toFixed(1)}%</span>
                      <span className="metric-label">Objective Score</span>
                    </div>
                  </div>
                  <div className="metric-card">
                    <div className="metric-icon warning">
                      <BarChart3 size={24} />
                    </div>
                    <div className="metric-info">
                      <span className="metric-value">{((results.optimization_metrics?.budget_utilization || 0) * 100).toFixed(0)}%</span>
                      <span className="metric-label">Budget Utilized</span>
                    </div>
                  </div>
                </div>
              </Card>

              {/* Selected Providers */}
              <Card className="providers-table-card" padding="none">
                <div className="table-header">
                  <h4>Selected Providers for Audit</h4>
                </div>
                <Table
                  columns={providerColumns}
                  data={results.provider_details || []}
                  sortable={true}
                  maxHeight="300px"
                />
              </Card>

              {/* Solver Comparison */}
              <Card className="comparison-card">
                <h4>Solver Performance Comparison</h4>
                <div className="comparison-content">
                  <div className="comparison-chart">
                    <BarChartComponent
                      data={comparisonData}
                      bars={[
                        { dataKey: 'time', name: 'Time (s)', color: '#7c3aed' },
                        { dataKey: 'quality', name: 'Quality (%)', color: '#06b6d4' }
                      ]}
                      height={200}
                    />
                  </div>
                  <div className="comparison-stats">
                    <div className="comparison-stat">
                      <span className="stat-label">Speedup Factor</span>
                      <span className="stat-value gradient-text">
                        {((results.comparison?.classical?.time || 1) / (results.comparison?.quantum?.time || 1)).toFixed(1)}x
                      </span>
                    </div>
                    <div className="comparison-stat">
                      <span className="stat-label">Quality Improvement</span>
                      <span className="stat-value">
                        +{(((results.comparison?.quantum?.quality || 0) - (results.comparison?.classical?.quality || 0)) * 100).toFixed(1)}%
                      </span>
                    </div>
                  </div>
                </div>
              </Card>
            </motion.div>
          )}

          {/* Empty State */}
          {!results && !isOptimizing && (
            <Card className="empty-state">
              <Atom size={48} className="empty-icon" />
              <h4>Ready to Optimize</h4>
              <p>Configure parameters and run the QUBO optimization to find the optimal set of providers for audit.</p>
            </Card>
          )}
        </div>
      </div>

      <style>{`
        .audit-optimization {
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

        .optimization-layout {
          display: grid;
          grid-template-columns: 320px 1fr;
          gap: var(--space-6);
        }

        .config-panel {
          padding: var(--space-6);
          height: fit-content;
          position: sticky;
          top: calc(var(--header-height) + var(--space-6));
        }

        .panel-header {
          display: flex;
          align-items: center;
          gap: var(--space-3);
          margin-bottom: var(--space-6);
        }

        .panel-header h3 {
          font-size: var(--text-lg);
          margin: 0;
        }

        .panel-header svg {
          color: var(--color-accent-quantum);
        }

        .config-form {
          display: flex;
          flex-direction: column;
          gap: var(--space-6);
        }

        .form-group {
          display: flex;
          flex-direction: column;
          gap: var(--space-3);
        }

        .form-group label {
          font-size: var(--text-sm);
          font-weight: var(--font-medium);
          color: var(--color-text-secondary);
        }

        .slider-container {
          display: flex;
          flex-direction: column;
          gap: var(--space-2);
        }

        .slider {
          -webkit-appearance: none;
          width: 100%;
          height: 6px;
          background: var(--color-bg-tertiary);
          border-radius: var(--radius-full);
          outline: none;
        }

        .slider::-webkit-slider-thumb {
          -webkit-appearance: none;
          width: 18px;
          height: 18px;
          background: var(--gradient-quantum);
          border-radius: 50%;
          cursor: pointer;
          box-shadow: var(--shadow-quantum);
        }

        .slider-value {
          font-size: var(--text-sm);
          color: var(--color-accent-quantum-light);
          text-align: right;
        }

        .solver-options {
          display: grid;
          grid-template-columns: 1fr 1fr;
          gap: var(--space-3);
        }

        .solver-option {
          display: flex;
          flex-direction: column;
          align-items: center;
          gap: var(--space-2);
          padding: var(--space-4);
          background: var(--color-bg-glass);
          border: 2px solid var(--color-border-primary);
          border-radius: var(--radius-lg);
          cursor: pointer;
          transition: all var(--transition-fast);
          color: var(--color-text-secondary);
        }

        .solver-option:hover {
          border-color: var(--color-accent-quantum);
          background: rgba(124, 58, 237, 0.05);
        }

        .solver-option.active {
          border-color: var(--color-accent-quantum);
          background: rgba(124, 58, 237, 0.1);
          color: var(--color-text-primary);
        }

        .solver-option.active svg {
          color: var(--color-accent-quantum);
        }

        .solver-name {
          font-weight: var(--font-semibold);
        }

        .solver-desc {
          font-size: var(--text-xs);
          color: var(--color-text-muted);
        }

        .results-panel {
          display: flex;
          flex-direction: column;
          gap: var(--space-4);
        }

        .progress-card {
          padding: var(--space-6);
        }

        .progress-content {
          display: flex;
          gap: var(--space-8);
          align-items: center;
        }

        .progress-info h4 {
          display: flex;
          align-items: center;
          gap: var(--space-2);
          font-size: var(--text-lg);
          margin-bottom: var(--space-2);
        }

        .progress-info h4 .spinning {
          animation: spin 2s linear infinite;
        }

        .progress-info p {
          color: var(--color-text-tertiary);
          margin-bottom: var(--space-4);
        }

        .progress-steps {
          display: flex;
          flex-direction: column;
          gap: var(--space-2);
        }

        .step {
          display: flex;
          align-items: center;
          gap: var(--space-2);
          font-size: var(--text-sm);
          color: var(--color-text-muted);
        }

        .step.complete {
          color: var(--color-accent-success);
        }

        .results-summary {
          padding: var(--space-6);
        }

        .summary-header {
          display: flex;
          justify-content: space-between;
          align-items: flex-start;
          margin-bottom: var(--space-6);
        }

        .summary-header h3 {
          font-size: var(--text-xl);
          margin-bottom: var(--space-2);
        }

        .summary-header p {
          display: flex;
          align-items: center;
          gap: var(--space-3);
        }

        .compute-time {
          display: flex;
          align-items: center;
          gap: var(--space-1);
          font-size: var(--text-sm);
          color: var(--color-text-muted);
        }

        .metrics-grid {
          display: grid;
          grid-template-columns: repeat(4, 1fr);
          gap: var(--space-4);
        }

        .metric-card {
          display: flex;
          gap: var(--space-3);
          padding: var(--space-4);
          background: var(--color-bg-glass);
          border-radius: var(--radius-lg);
        }

        .metric-icon {
          width: 48px;
          height: 48px;
          background: rgba(124, 58, 237, 0.1);
          border-radius: var(--radius-lg);
          display: flex;
          align-items: center;
          justify-content: center;
          color: var(--color-accent-quantum);
        }

        .metric-icon.success {
          background: rgba(16, 185, 129, 0.1);
          color: var(--color-accent-success);
        }

        .metric-icon.cyan {
          background: rgba(6, 182, 212, 0.1);
          color: var(--color-accent-cyan);
        }

        .metric-icon.warning {
          background: rgba(245, 158, 11, 0.1);
          color: var(--color-accent-warning);
        }

        .metric-info {
          display: flex;
          flex-direction: column;
        }

        .metric-value {
          font-size: var(--text-xl);
          font-weight: var(--font-bold);
        }

        .metric-label {
          font-size: var(--text-xs);
          color: var(--color-text-muted);
        }

        .providers-table-card {
          overflow: hidden;
        }

        .table-header {
          padding: var(--space-4) var(--space-6);
          border-bottom: 1px solid var(--color-border-secondary);
        }

        .table-header h4 {
          margin: 0;
          font-size: var(--text-base);
        }

        .mono-text {
          font-family: monospace;
          color: var(--color-accent-cyan);
        }

        .score-display {
          display: flex;
          align-items: center;
          gap: var(--space-2);
        }

        .mini-bar {
          width: 60px;
          height: 6px;
          background: var(--color-bg-tertiary);
          border-radius: var(--radius-full);
          overflow: hidden;
        }

        .mini-fill {
          height: 100%;
          border-radius: var(--radius-full);
        }

        .money-value {
          color: var(--color-accent-success);
          font-weight: var(--font-semibold);
        }

        .comparison-card {
          padding: var(--space-6);
        }

        .comparison-card h4 {
          margin-bottom: var(--space-4);
        }

        .comparison-content {
          display: grid;
          grid-template-columns: 1fr auto;
          gap: var(--space-6);
          align-items: center;
        }

        .comparison-stats {
          display: flex;
          flex-direction: column;
          gap: var(--space-4);
        }

        .comparison-stat {
          display: flex;
          flex-direction: column;
          padding: var(--space-4);
          background: var(--color-bg-glass);
          border-radius: var(--radius-lg);
          min-width: 150px;
        }

        .comparison-stat .stat-label {
          font-size: var(--text-xs);
          color: var(--color-text-muted);
          margin-bottom: var(--space-1);
        }

        .comparison-stat .stat-value {
          font-size: var(--text-xl);
          font-weight: var(--font-bold);
        }

        .empty-state {
          display: flex;
          flex-direction: column;
          align-items: center;
          justify-content: center;
          padding: var(--space-12);
          text-align: center;
        }

        .empty-icon {
          color: var(--color-text-muted);
          margin-bottom: var(--space-4);
        }

        .empty-state h4 {
          margin-bottom: var(--space-2);
        }

        .empty-state p {
          color: var(--color-text-tertiary);
          max-width: 400px;
        }

        @media (max-width: 1024px) {
          .optimization-layout {
            grid-template-columns: 1fr;
          }

          .config-panel {
            position: relative;
            top: 0;
          }

          .metrics-grid {
            grid-template-columns: repeat(2, 1fr);
          }

          .comparison-content {
            grid-template-columns: 1fr;
          }
        }
      `}</style>
    </div>
  );
}
