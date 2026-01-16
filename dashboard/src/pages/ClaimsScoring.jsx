import { useState, useMemo } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  Search,
  Filter,
  Upload,
  Download,
  X,
  AlertTriangle,
  CheckCircle,
  Clock,
  FileText,
  ChevronRight
} from 'lucide-react';
import Card from '../components/ui/Card';
import Button from '../components/ui/Button';
import Badge from '../components/ui/Badge';
import Table from '../components/ui/Table';
import { BarChartComponent } from '../components/ui/Chart';
import { useClaimsScoring } from '../hooks/useApi';
import { formatCurrency } from '../data/mockData';

export default function ClaimsScoring() {
  const { claims, loading, isDemo } = useClaimsScoring();
  const [selectedClaim, setSelectedClaim] = useState(null);
  const [filterTier, setFilterTier] = useState('all');
  const [searchQuery, setSearchQuery] = useState('');

  const filteredClaims = useMemo(() => {
    return claims.filter(claim => {
      const matchesTier = filterTier === 'all' || claim.risk_tier.toLowerCase() === filterTier;
      const matchesSearch = searchQuery === '' ||
        claim.id.toLowerCase().includes(searchQuery.toLowerCase()) ||
        claim.beneficiary.toLowerCase().includes(searchQuery.toLowerCase()) ||
        claim.provider.toLowerCase().includes(searchQuery.toLowerCase());
      return matchesTier && matchesSearch;
    });
  }, [claims, filterTier, searchQuery]);

  const riskTiers = [
    { value: 'all', label: 'All Claims', count: claims.length },
    { value: 'critical', label: 'Critical', count: claims.filter(c => c.risk_tier === 'Critical').length },
    { value: 'high', label: 'High', count: claims.filter(c => c.risk_tier === 'High').length },
    { value: 'medium', label: 'Medium', count: claims.filter(c => c.risk_tier === 'Medium').length },
    { value: 'low', label: 'Low', count: claims.filter(c => c.risk_tier === 'Low').length }
  ];

  const columns = [
    {
      key: 'id',
      label: 'Claim ID',
      render: (value) => <span className="claim-id">{value}</span>
    },
    {
      key: 'beneficiary',
      label: 'Beneficiary',
      render: (value) => <span className="mono-text">{value}</span>
    },
    {
      key: 'provider',
      label: 'Provider',
      render: (value) => <span className="mono-text">{value}</span>
    },
    {
      key: 'procedure',
      label: 'Procedure'
    },
    {
      key: 'amount',
      label: 'Amount',
      render: (value) => formatCurrency(value)
    },
    {
      key: 'fraud_probability',
      label: 'Fraud Score',
      render: (value) => (
        <div className="score-cell">
          <div className="score-bar">
            <div
              className="score-fill"
              style={{
                width: `${value * 100}%`,
                background: value > 0.8 ? 'var(--color-accent-danger)' :
                          value > 0.6 ? 'var(--color-accent-warning)' :
                          value > 0.4 ? 'var(--color-accent-cyan)' :
                          'var(--color-accent-success)'
              }}
            />
          </div>
          <span className="score-value">{(value * 100).toFixed(1)}%</span>
        </div>
      )
    },
    {
      key: 'risk_tier',
      label: 'Risk Tier',
      render: (value) => (
        <Badge variant={value.toLowerCase()}>{value}</Badge>
      )
    },
    {
      key: 'status',
      label: 'Status',
      render: (value) => {
        const statusConfig = {
          Flagged: { icon: AlertTriangle, color: 'danger' },
          'Under Review': { icon: Clock, color: 'warning' },
          Pending: { icon: Clock, color: 'info' },
          Approved: { icon: CheckCircle, color: 'success' }
        };
        const config = statusConfig[value] || statusConfig.Pending;
        return (
          <div className="status-cell">
            <config.icon size={14} />
            <span>{value}</span>
          </div>
        );
      }
    },
    {
      key: 'actions',
      label: '',
      sortable: false,
      render: (_, row) => (
        <Button
          variant="ghost"
          size="sm"
          icon={ChevronRight}
          onClick={(e) => {
            e.stopPropagation();
            setSelectedClaim(row);
          }}
        />
      )
    }
  ];

  // SHAP explanation mock data
  const shapData = selectedClaim ? [
    { feature: 'Claim Amount', impact: 0.35, direction: 'positive' },
    { feature: 'Provider History', impact: 0.28, direction: 'positive' },
    { feature: 'Procedure Type', impact: 0.18, direction: 'positive' },
    { feature: 'Time Pattern', impact: 0.12, direction: 'positive' },
    { feature: 'Geographic', impact: -0.08, direction: 'negative' },
    { feature: 'Beneficiary History', impact: -0.05, direction: 'negative' }
  ] : [];

  return (
    <div className="claims-scoring">
      {isDemo && (
        <div className="demo-indicator">
          <span>Demo Mode</span>
        </div>
      )}

      {/* Controls */}
      <div className="controls-section">
        <div className="search-filter">
          <div className="search-box">
            <Search size={18} />
            <input
              type="text"
              placeholder="Search claims, beneficiaries, providers..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
            />
          </div>

          <div className="filter-tabs">
            {riskTiers.map((tier) => (
              <button
                key={tier.value}
                className={`filter-tab ${filterTier === tier.value ? 'active' : ''}`}
                onClick={() => setFilterTier(tier.value)}
              >
                <span>{tier.label}</span>
                <span className="count">{tier.count}</span>
              </button>
            ))}
          </div>
        </div>

        <div className="action-buttons">
          <Button variant="secondary" icon={Upload} size="sm">
            Batch Upload
          </Button>
          <Button variant="secondary" icon={Download} size="sm">
            Export
          </Button>
        </div>
      </div>

      {/* Claims Table */}
      <Card padding="none">
        <Table
          columns={columns}
          data={filteredClaims}
          loading={loading}
          onRowClick={setSelectedClaim}
          selectedRow={selectedClaim}
          maxHeight="600px"
          emptyMessage="No claims match your filters"
        />
      </Card>

      {/* Claim Detail Modal */}
      <AnimatePresence>
        {selectedClaim && (
          <motion.div
            className="modal-overlay"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={() => setSelectedClaim(null)}
          >
            <motion.div
              className="modal-content"
              initial={{ opacity: 0, scale: 0.95, y: 20 }}
              animate={{ opacity: 1, scale: 1, y: 0 }}
              exit={{ opacity: 0, scale: 0.95, y: 20 }}
              onClick={(e) => e.stopPropagation()}
            >
              <div className="modal-header">
                <div>
                  <h2>Claim Analysis</h2>
                  <p>{selectedClaim.id}</p>
                </div>
                <button className="close-btn" onClick={() => setSelectedClaim(null)}>
                  <X size={20} />
                </button>
              </div>

              <div className="modal-body">
                <div className="claim-overview">
                  <div className="overview-item">
                    <span className="label">Fraud Probability</span>
                    <span className="value large" style={{
                      color: selectedClaim.fraud_probability > 0.7 ? 'var(--color-accent-danger)' :
                             selectedClaim.fraud_probability > 0.4 ? 'var(--color-accent-warning)' :
                             'var(--color-accent-success)'
                    }}>
                      {(selectedClaim.fraud_probability * 100).toFixed(1)}%
                    </span>
                  </div>
                  <div className="overview-item">
                    <span className="label">Risk Tier</span>
                    <Badge variant={selectedClaim.risk_tier.toLowerCase()} size="lg">
                      {selectedClaim.risk_tier}
                    </Badge>
                  </div>
                  <div className="overview-item">
                    <span className="label">Amount</span>
                    <span className="value">{formatCurrency(selectedClaim.amount)}</span>
                  </div>
                  <div className="overview-item">
                    <span className="label">Status</span>
                    <span className="value">{selectedClaim.status}</span>
                  </div>
                </div>

                <div className="claim-details">
                  <h4>Claim Information</h4>
                  <div className="details-grid">
                    <div className="detail-item">
                      <span className="label">Beneficiary</span>
                      <span className="value">{selectedClaim.beneficiary}</span>
                    </div>
                    <div className="detail-item">
                      <span className="label">Provider</span>
                      <span className="value">{selectedClaim.provider}</span>
                    </div>
                    <div className="detail-item">
                      <span className="label">Procedure</span>
                      <span className="value">{selectedClaim.procedure}</span>
                    </div>
                    <div className="detail-item">
                      <span className="label">Date</span>
                      <span className="value">{selectedClaim.date}</span>
                    </div>
                  </div>
                </div>

                <div className="shap-explanation">
                  <h4>SHAP Feature Importance</h4>
                  <p className="explanation-text">
                    Key factors contributing to the fraud probability score
                  </p>
                  <div className="shap-bars">
                    {shapData.map((item, index) => (
                      <motion.div
                        key={item.feature}
                        className="shap-item"
                        initial={{ opacity: 0, x: -20 }}
                        animate={{ opacity: 1, x: 0 }}
                        transition={{ delay: index * 0.1 }}
                      >
                        <span className="feature-name">{item.feature}</span>
                        <div className="shap-bar-container">
                          <div
                            className={`shap-bar ${item.direction}`}
                            style={{ width: `${Math.abs(item.impact) * 200}%` }}
                          />
                        </div>
                        <span className="impact-value">
                          {item.direction === 'positive' ? '+' : ''}{(item.impact * 100).toFixed(0)}%
                        </span>
                      </motion.div>
                    ))}
                  </div>
                </div>
              </div>

              <div className="modal-footer">
                <Button variant="secondary" onClick={() => setSelectedClaim(null)}>
                  Close
                </Button>
                <Button variant="primary" icon={FileText}>
                  Generate Report
                </Button>
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>

      <style>{`
        .claims-scoring {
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

        .controls-section {
          display: flex;
          justify-content: space-between;
          align-items: flex-start;
          gap: var(--space-4);
          flex-wrap: wrap;
        }

        .search-filter {
          display: flex;
          flex-direction: column;
          gap: var(--space-4);
          flex: 1;
        }

        .search-box {
          display: flex;
          align-items: center;
          gap: var(--space-3);
          padding: var(--space-3) var(--space-4);
          background: var(--color-bg-card);
          border: 1px solid var(--color-border-primary);
          border-radius: var(--radius-lg);
          max-width: 400px;
        }

        .search-box svg {
          color: var(--color-text-muted);
          flex-shrink: 0;
        }

        .search-box input {
          flex: 1;
          background: none;
          border: none;
          color: var(--color-text-primary);
          font-size: var(--text-sm);
        }

        .search-box input:focus {
          outline: none;
        }

        .filter-tabs {
          display: flex;
          gap: var(--space-2);
          flex-wrap: wrap;
        }

        .filter-tab {
          display: flex;
          align-items: center;
          gap: var(--space-2);
          padding: var(--space-2) var(--space-3);
          background: var(--color-bg-glass);
          border: 1px solid var(--color-border-primary);
          border-radius: var(--radius-md);
          color: var(--color-text-secondary);
          font-size: var(--text-sm);
          cursor: pointer;
          transition: all var(--transition-fast);
        }

        .filter-tab:hover {
          border-color: var(--color-accent-quantum);
          color: var(--color-text-primary);
        }

        .filter-tab.active {
          background: rgba(124, 58, 237, 0.1);
          border-color: var(--color-accent-quantum);
          color: var(--color-accent-quantum-light);
        }

        .filter-tab .count {
          padding: 2px 6px;
          background: var(--color-bg-tertiary);
          border-radius: var(--radius-sm);
          font-size: var(--text-xs);
        }

        .filter-tab.active .count {
          background: rgba(124, 58, 237, 0.2);
        }

        .action-buttons {
          display: flex;
          gap: var(--space-2);
        }

        .claim-id {
          font-family: monospace;
          color: var(--color-accent-cyan);
        }

        .mono-text {
          font-family: monospace;
          font-size: var(--text-xs);
        }

        .score-cell {
          display: flex;
          align-items: center;
          gap: var(--space-2);
        }

        .score-bar {
          width: 60px;
          height: 6px;
          background: var(--color-bg-tertiary);
          border-radius: var(--radius-full);
          overflow: hidden;
        }

        .score-fill {
          height: 100%;
          border-radius: var(--radius-full);
          transition: width var(--transition-slow);
        }

        .score-value {
          font-size: var(--text-xs);
          font-weight: var(--font-semibold);
          min-width: 45px;
        }

        .status-cell {
          display: flex;
          align-items: center;
          gap: var(--space-2);
          font-size: var(--text-sm);
        }

        /* Modal Styles */
        .modal-overlay {
          position: fixed;
          top: 0;
          left: 0;
          right: 0;
          bottom: 0;
          background: rgba(0, 0, 0, 0.8);
          backdrop-filter: blur(4px);
          display: flex;
          align-items: center;
          justify-content: center;
          z-index: var(--z-modal);
          padding: var(--space-4);
        }

        .modal-content {
          background: var(--color-bg-secondary);
          border: 1px solid var(--color-border-primary);
          border-radius: var(--radius-2xl);
          width: 100%;
          max-width: 700px;
          max-height: 90vh;
          overflow: hidden;
          display: flex;
          flex-direction: column;
        }

        .modal-header {
          display: flex;
          justify-content: space-between;
          align-items: center;
          padding: var(--space-6);
          border-bottom: 1px solid var(--color-border-secondary);
        }

        .modal-header h2 {
          font-size: var(--text-xl);
          margin: 0;
        }

        .modal-header p {
          font-size: var(--text-sm);
          color: var(--color-accent-cyan);
          margin: var(--space-1) 0 0 0;
          font-family: monospace;
        }

        .close-btn {
          width: 36px;
          height: 36px;
          background: var(--color-bg-glass);
          border: 1px solid var(--color-border-primary);
          border-radius: var(--radius-md);
          color: var(--color-text-secondary);
          cursor: pointer;
          display: flex;
          align-items: center;
          justify-content: center;
          transition: all var(--transition-fast);
        }

        .close-btn:hover {
          background: var(--color-bg-card-hover);
          color: var(--color-text-primary);
        }

        .modal-body {
          flex: 1;
          overflow-y: auto;
          padding: var(--space-6);
          display: flex;
          flex-direction: column;
          gap: var(--space-6);
        }

        .claim-overview {
          display: grid;
          grid-template-columns: repeat(4, 1fr);
          gap: var(--space-4);
          padding: var(--space-4);
          background: var(--color-bg-glass);
          border-radius: var(--radius-lg);
        }

        .overview-item {
          display: flex;
          flex-direction: column;
          gap: var(--space-1);
        }

        .overview-item .label {
          font-size: var(--text-xs);
          color: var(--color-text-muted);
        }

        .overview-item .value {
          font-size: var(--text-lg);
          font-weight: var(--font-semibold);
        }

        .overview-item .value.large {
          font-size: var(--text-2xl);
        }

        .claim-details h4,
        .shap-explanation h4 {
          font-size: var(--text-base);
          margin-bottom: var(--space-3);
        }

        .details-grid {
          display: grid;
          grid-template-columns: repeat(2, 1fr);
          gap: var(--space-4);
        }

        .detail-item {
          display: flex;
          flex-direction: column;
          gap: var(--space-1);
        }

        .detail-item .label {
          font-size: var(--text-xs);
          color: var(--color-text-muted);
        }

        .detail-item .value {
          font-size: var(--text-sm);
          color: var(--color-text-primary);
        }

        .explanation-text {
          font-size: var(--text-sm);
          color: var(--color-text-tertiary);
          margin-bottom: var(--space-4);
        }

        .shap-bars {
          display: flex;
          flex-direction: column;
          gap: var(--space-3);
        }

        .shap-item {
          display: grid;
          grid-template-columns: 120px 1fr 60px;
          align-items: center;
          gap: var(--space-3);
        }

        .feature-name {
          font-size: var(--text-sm);
          color: var(--color-text-secondary);
        }

        .shap-bar-container {
          height: 20px;
          background: var(--color-bg-tertiary);
          border-radius: var(--radius-sm);
          overflow: hidden;
        }

        .shap-bar {
          height: 100%;
          border-radius: var(--radius-sm);
          transition: width var(--transition-slow);
        }

        .shap-bar.positive {
          background: linear-gradient(90deg, var(--color-accent-danger), var(--color-accent-warning));
        }

        .shap-bar.negative {
          background: linear-gradient(90deg, var(--color-accent-success), var(--color-accent-cyan));
        }

        .impact-value {
          font-size: var(--text-sm);
          font-weight: var(--font-medium);
          text-align: right;
        }

        .modal-footer {
          display: flex;
          justify-content: flex-end;
          gap: var(--space-3);
          padding: var(--space-4) var(--space-6);
          border-top: 1px solid var(--color-border-secondary);
        }

        @media (max-width: 768px) {
          .claim-overview {
            grid-template-columns: repeat(2, 1fr);
          }

          .shap-item {
            grid-template-columns: 100px 1fr 50px;
          }
        }
      `}</style>
    </div>
  );
}
