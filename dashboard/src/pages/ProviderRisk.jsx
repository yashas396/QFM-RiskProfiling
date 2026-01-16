import { useState, useMemo } from 'react';
import { motion } from 'framer-motion';
import {
  Building2,
  TrendingUp,
  AlertCircle,
  BarChart3,
  MapPin,
  Activity,
  Network,
  DollarSign,
  FileText
} from 'lucide-react';
import Card from '../components/ui/Card';
import Button from '../components/ui/Button';
import Badge from '../components/ui/Badge';
import { RadarChartComponent, BarChartComponent } from '../components/ui/Chart';
import ProgressRing from '../components/ui/ProgressRing';
import { useProviderRisk } from '../hooks/useApi';
import { formatCurrency, formatNumber } from '../data/mockData';

export default function ProviderRisk() {
  const { providers, loading, isDemo } = useProviderRisk();
  const [selectedProvider, setSelectedProvider] = useState(null);
  const [sortBy, setSortBy] = useState('composite_score');
  const [sortOrder, setSortOrder] = useState('desc');

  const sortedProviders = useMemo(() => {
    return [...providers].sort((a, b) => {
      const aVal = a[sortBy];
      const bVal = b[sortBy];
      return sortOrder === 'desc' ? bVal - aVal : aVal - bVal;
    });
  }, [providers, sortBy, sortOrder]);

  const selected = selectedProvider || sortedProviders[0];

  const radarData = selected ? [
    { subject: 'Volume', value: selected.components?.volume * 100 || 0 },
    { subject: 'Amount', value: selected.components?.amount * 100 || 0 },
    { subject: 'Pattern', value: selected.components?.pattern * 100 || 0 },
    { subject: 'Network', value: selected.components?.network * 100 || 0 }
  ] : [];

  const getRiskColor = (score) => {
    if (score >= 0.7) return 'danger';
    if (score >= 0.5) return 'warning';
    if (score >= 0.3) return 'cyan';
    return 'success';
  };

  const comparisonData = providers.slice(0, 8).map(p => ({
    name: p.name.split(' ')[0],
    score: Math.round(p.composite_score * 100)
  }));

  if (loading) {
    return (
      <div className="loading-state">
        <div className="skeleton" style={{ height: 400 }} />
      </div>
    );
  }

  return (
    <div className="provider-risk">
      {isDemo && (
        <div className="demo-indicator">
          <span>Demo Mode</span>
        </div>
      )}

      <div className="main-content">
        {/* Provider Leaderboard */}
        <Card className="leaderboard-card">
          <div className="card-header">
            <div>
              <h3>Provider Risk Leaderboard</h3>
              <p>Ranked by composite risk score</p>
            </div>
            <div className="sort-controls">
              <select
                value={sortBy}
                onChange={(e) => setSortBy(e.target.value)}
                className="sort-select"
              >
                <option value="composite_score">Risk Score</option>
                <option value="claims_count">Claim Count</option>
                <option value="total_amount">Total Amount</option>
              </select>
              <button
                className="sort-order-btn"
                onClick={() => setSortOrder(prev => prev === 'desc' ? 'asc' : 'desc')}
              >
                {sortOrder === 'desc' ? '↓' : '↑'}
              </button>
            </div>
          </div>

          <div className="provider-list">
            {sortedProviders.map((provider, index) => (
              <motion.div
                key={provider.id}
                className={`provider-item ${selected?.id === provider.id ? 'selected' : ''}`}
                onClick={() => setSelectedProvider(provider)}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: index * 0.05 }}
                whileHover={{ x: 4 }}
              >
                <div className="rank">#{index + 1}</div>
                <div className="provider-info">
                  <div className="provider-name">{provider.name}</div>
                  <div className="provider-meta">
                    <MapPin size={12} />
                    <span>{provider.location}</span>
                    <span className="separator">•</span>
                    <span>{provider.specialty}</span>
                  </div>
                </div>
                <div className="provider-stats">
                  <div className="stat">
                    <span className="stat-value">{provider.claims_count}</span>
                    <span className="stat-label">Claims</span>
                  </div>
                  <div className="stat">
                    <span className="stat-value">{formatCurrency(provider.total_amount)}</span>
                    <span className="stat-label">Total</span>
                  </div>
                </div>
                <div className="risk-score">
                  <ProgressRing
                    progress={provider.composite_score * 100}
                    size={60}
                    strokeWidth={6}
                    color={getRiskColor(provider.composite_score)}
                    showValue={true}
                  />
                </div>
              </motion.div>
            ))}
          </div>
        </Card>

        {/* Provider Detail Panel */}
        {selected && (
          <div className="detail-panel">
            <Card className="detail-header-card">
              <div className="detail-header">
                <div className="provider-identity">
                  <div className="provider-avatar">
                    <Building2 size={28} />
                  </div>
                  <div>
                    <h2>{selected.name}</h2>
                    <div className="provider-id">{selected.id}</div>
                  </div>
                </div>
                <Badge
                  variant={getRiskColor(selected.composite_score)}
                  size="lg"
                >
                  {selected.composite_score >= 0.7 ? 'High Risk' :
                   selected.composite_score >= 0.5 ? 'Medium Risk' :
                   selected.composite_score >= 0.3 ? 'Moderate' : 'Low Risk'}
                </Badge>
              </div>

              <div className="detail-stats">
                <div className="detail-stat">
                  <FileText size={18} />
                  <div>
                    <span className="value">{selected.claims_count}</span>
                    <span className="label">Total Claims</span>
                  </div>
                </div>
                <div className="detail-stat">
                  <DollarSign size={18} />
                  <div>
                    <span className="value">{formatCurrency(selected.total_amount)}</span>
                    <span className="label">Claim Value</span>
                  </div>
                </div>
                <div className="detail-stat">
                  <MapPin size={18} />
                  <div>
                    <span className="value">{selected.location}</span>
                    <span className="label">Location</span>
                  </div>
                </div>
                <div className="detail-stat">
                  <Activity size={18} />
                  <div>
                    <span className="value">{selected.specialty}</span>
                    <span className="label">Specialty</span>
                  </div>
                </div>
              </div>
            </Card>

            {/* Risk Components */}
            <Card className="components-card">
              <h4>Risk Component Breakdown</h4>
              <p>Multi-dimensional risk assessment factors</p>

              <div className="components-content">
                <div className="radar-chart">
                  <RadarChartComponent
                    data={radarData}
                    dataKeys={[{ dataKey: 'value', name: 'Risk Score', color: '#7c3aed' }]}
                    height={250}
                  />
                </div>

                <div className="component-bars">
                  {Object.entries(selected.components || {}).map(([key, value]) => (
                    <div key={key} className="component-item">
                      <div className="component-header">
                        <span className="component-name">
                          {key === 'volume' && <BarChart3 size={14} />}
                          {key === 'amount' && <DollarSign size={14} />}
                          {key === 'pattern' && <Activity size={14} />}
                          {key === 'network' && <Network size={14} />}
                          {key.charAt(0).toUpperCase() + key.slice(1)} Anomaly
                        </span>
                        <span className="component-value">{(value * 100).toFixed(0)}%</span>
                      </div>
                      <div className="component-bar">
                        <motion.div
                          className="component-fill"
                          initial={{ width: 0 }}
                          animate={{ width: `${value * 100}%` }}
                          transition={{ duration: 0.8, ease: 'easeOut' }}
                          style={{
                            background: value > 0.7 ? 'var(--gradient-danger)' :
                                       value > 0.5 ? 'var(--gradient-warning)' :
                                       'var(--gradient-quantum)'
                          }}
                        />
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </Card>

            {/* Anomaly Flags */}
            {selected.anomaly_flags?.length > 0 && (
              <Card className="flags-card">
                <h4>Anomaly Flags</h4>
                <div className="flags-list">
                  {selected.anomaly_flags.map((flag, index) => (
                    <motion.div
                      key={index}
                      className="flag-item"
                      initial={{ opacity: 0, y: 10 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ delay: index * 0.1 }}
                    >
                      <AlertCircle size={16} />
                      <span>{flag}</span>
                    </motion.div>
                  ))}
                </div>
              </Card>
            )}

            {/* Peer Comparison */}
            <Card className="comparison-card">
              <h4>Peer Comparison</h4>
              <p>Risk scores compared to similar providers</p>
              <BarChartComponent
                data={comparisonData}
                bars={[{ dataKey: 'score', name: 'Risk Score', color: '#7c3aed' }]}
                height={200}
              />
            </Card>
          </div>
        )}
      </div>

      <style>{`
        .provider-risk {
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

        .main-content {
          display: grid;
          grid-template-columns: 1fr 1.2fr;
          gap: var(--space-6);
        }

        .leaderboard-card {
          padding: var(--space-6);
          max-height: calc(100vh - 180px);
          display: flex;
          flex-direction: column;
        }

        .card-header {
          display: flex;
          justify-content: space-between;
          align-items: flex-start;
          margin-bottom: var(--space-4);
        }

        .card-header h3 {
          font-size: var(--text-lg);
          margin-bottom: var(--space-1);
        }

        .card-header p,
        .components-card p,
        .comparison-card p {
          font-size: var(--text-sm);
          color: var(--color-text-muted);
          margin: 0;
        }

        .sort-controls {
          display: flex;
          gap: var(--space-2);
        }

        .sort-select {
          padding: var(--space-2) var(--space-3);
          background: var(--color-bg-tertiary);
          border: 1px solid var(--color-border-primary);
          border-radius: var(--radius-md);
          color: var(--color-text-primary);
          font-size: var(--text-sm);
          cursor: pointer;
        }

        .sort-order-btn {
          width: 36px;
          height: 36px;
          background: var(--color-bg-tertiary);
          border: 1px solid var(--color-border-primary);
          border-radius: var(--radius-md);
          color: var(--color-text-secondary);
          cursor: pointer;
          font-size: var(--text-lg);
          transition: all var(--transition-fast);
        }

        .sort-order-btn:hover {
          border-color: var(--color-accent-quantum);
          color: var(--color-text-primary);
        }

        .provider-list {
          flex: 1;
          overflow-y: auto;
          display: flex;
          flex-direction: column;
          gap: var(--space-2);
        }

        .provider-item {
          display: flex;
          align-items: center;
          gap: var(--space-4);
          padding: var(--space-4);
          background: var(--color-bg-glass);
          border: 1px solid transparent;
          border-radius: var(--radius-lg);
          cursor: pointer;
          transition: all var(--transition-fast);
        }

        .provider-item:hover {
          background: var(--color-bg-card-hover);
          border-color: var(--color-border-primary);
        }

        .provider-item.selected {
          background: rgba(124, 58, 237, 0.1);
          border-color: var(--color-accent-quantum);
        }

        .rank {
          width: 32px;
          height: 32px;
          background: var(--color-bg-tertiary);
          border-radius: var(--radius-md);
          display: flex;
          align-items: center;
          justify-content: center;
          font-size: var(--text-sm);
          font-weight: var(--font-semibold);
          color: var(--color-text-tertiary);
        }

        .provider-item.selected .rank {
          background: var(--gradient-quantum);
          color: white;
        }

        .provider-info {
          flex: 1;
          min-width: 0;
        }

        .provider-name {
          font-weight: var(--font-medium);
          color: var(--color-text-primary);
          margin-bottom: var(--space-1);
          white-space: nowrap;
          overflow: hidden;
          text-overflow: ellipsis;
        }

        .provider-meta {
          display: flex;
          align-items: center;
          gap: var(--space-2);
          font-size: var(--text-xs);
          color: var(--color-text-muted);
        }

        .separator {
          color: var(--color-text-muted);
        }

        .provider-stats {
          display: flex;
          gap: var(--space-4);
        }

        .stat {
          display: flex;
          flex-direction: column;
          align-items: flex-end;
        }

        .stat-value {
          font-size: var(--text-sm);
          font-weight: var(--font-semibold);
        }

        .stat-label {
          font-size: var(--text-xs);
          color: var(--color-text-muted);
        }

        .detail-panel {
          display: flex;
          flex-direction: column;
          gap: var(--space-4);
        }

        .detail-header-card {
          padding: var(--space-6);
        }

        .detail-header {
          display: flex;
          justify-content: space-between;
          align-items: flex-start;
          margin-bottom: var(--space-6);
        }

        .provider-identity {
          display: flex;
          gap: var(--space-4);
        }

        .provider-avatar {
          width: 56px;
          height: 56px;
          background: var(--gradient-quantum);
          border-radius: var(--radius-lg);
          display: flex;
          align-items: center;
          justify-content: center;
          color: white;
        }

        .provider-identity h2 {
          font-size: var(--text-xl);
          margin: 0 0 var(--space-1) 0;
        }

        .provider-id {
          font-family: monospace;
          font-size: var(--text-sm);
          color: var(--color-accent-cyan);
        }

        .detail-stats {
          display: grid;
          grid-template-columns: repeat(4, 1fr);
          gap: var(--space-4);
        }

        .detail-stat {
          display: flex;
          align-items: flex-start;
          gap: var(--space-3);
          padding: var(--space-3);
          background: var(--color-bg-glass);
          border-radius: var(--radius-md);
        }

        .detail-stat svg {
          color: var(--color-accent-quantum);
          flex-shrink: 0;
          margin-top: 2px;
        }

        .detail-stat .value {
          display: block;
          font-weight: var(--font-semibold);
          margin-bottom: var(--space-1);
        }

        .detail-stat .label {
          display: block;
          font-size: var(--text-xs);
          color: var(--color-text-muted);
        }

        .components-card,
        .flags-card,
        .comparison-card {
          padding: var(--space-5);
        }

        .components-card h4,
        .flags-card h4,
        .comparison-card h4 {
          font-size: var(--text-base);
          margin-bottom: var(--space-1);
        }

        .components-content {
          display: grid;
          grid-template-columns: 1fr 1fr;
          gap: var(--space-6);
          margin-top: var(--space-4);
        }

        .component-bars {
          display: flex;
          flex-direction: column;
          gap: var(--space-4);
          justify-content: center;
        }

        .component-header {
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: var(--space-2);
        }

        .component-name {
          display: flex;
          align-items: center;
          gap: var(--space-2);
          font-size: var(--text-sm);
          color: var(--color-text-secondary);
        }

        .component-value {
          font-size: var(--text-sm);
          font-weight: var(--font-semibold);
        }

        .component-bar {
          height: 8px;
          background: var(--color-bg-tertiary);
          border-radius: var(--radius-full);
          overflow: hidden;
        }

        .component-fill {
          height: 100%;
          border-radius: var(--radius-full);
        }

        .flags-list {
          display: flex;
          flex-wrap: wrap;
          gap: var(--space-2);
          margin-top: var(--space-4);
        }

        .flag-item {
          display: flex;
          align-items: center;
          gap: var(--space-2);
          padding: var(--space-2) var(--space-3);
          background: rgba(245, 158, 11, 0.1);
          border: 1px solid rgba(245, 158, 11, 0.3);
          border-radius: var(--radius-md);
          color: var(--color-accent-warning-light);
          font-size: var(--text-sm);
        }

        @media (max-width: 1280px) {
          .main-content {
            grid-template-columns: 1fr;
          }

          .leaderboard-card {
            max-height: none;
          }

          .detail-stats {
            grid-template-columns: repeat(2, 1fr);
          }

          .components-content {
            grid-template-columns: 1fr;
          }
        }
      `}</style>
    </div>
  );
}
