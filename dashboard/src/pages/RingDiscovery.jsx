import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  Network,
  Play,
  Users,
  AlertTriangle,
  Link2,
  Shield,
  Zap,
  FileText,
  ChevronRight
} from 'lucide-react';
import Card from '../components/ui/Card';
import Button from '../components/ui/Button';
import Badge from '../components/ui/Badge';
import NetworkGraph from '../components/ui/NetworkGraph';
import ProgressRing from '../components/ui/ProgressRing';
import { useRingDiscovery } from '../hooks/useApi';

export default function RingDiscovery() {
  const { rings, loading, isDemo, discoverRings, setRings } = useRingDiscovery();
  const [selectedNode, setSelectedNode] = useState(null);
  const [selectedCommunity, setSelectedCommunity] = useState(null);
  const [isDiscovering, setIsDiscovering] = useState(false);

  const handleDiscover = async () => {
    setIsDiscovering(true);
    setSelectedNode(null);
    setSelectedCommunity(null);

    try {
      await discoverRings({
        min_community_size: 3,
        similarity_threshold: 0.3
      });
    } finally {
      setIsDiscovering(false);
    }
  };

  // Auto-run discovery on mount if no data
  useEffect(() => {
    if (!rings && !loading) {
      handleDiscover();
    }
  }, []);

  const getCommunityColor = (communityId) => {
    const colors = ['#7c3aed', '#06b6d4', '#10b981', '#f59e0b', '#ef4444', '#ec4899'];
    return colors[communityId % colors.length];
  };

  const getRiskLabel = (risk) => {
    if (risk >= 0.7) return { label: 'High Risk', variant: 'critical' };
    if (risk >= 0.5) return { label: 'Medium Risk', variant: 'high' };
    if (risk >= 0.3) return { label: 'Moderate', variant: 'medium' };
    return { label: 'Low Risk', variant: 'low' };
  };

  return (
    <div className="ring-discovery">
      {isDemo && (
        <div className="demo-indicator">
          <span>Demo Mode</span>
        </div>
      )}

      {/* Controls */}
      <div className="controls-bar">
        <div className="discovery-status">
          {rings && (
            <>
              <Badge variant="quantum" dot pulse>
                {rings.communities_found} Communities Detected
              </Badge>
              <Badge variant="info">
                {rings.total_nodes} Nodes
              </Badge>
              <Badge variant="info">
                {rings.total_edges} Connections
              </Badge>
            </>
          )}
        </div>
        <Button
          variant="primary"
          icon={isDiscovering ? undefined : Network}
          onClick={handleDiscover}
          loading={isDiscovering}
          disabled={isDiscovering}
        >
          {isDiscovering ? 'Discovering...' : 'Run Discovery'}
        </Button>
      </div>

      <div className="main-layout">
        {/* Network Graph */}
        <Card className="graph-card" padding="none">
          {isDiscovering ? (
            <div className="discovering-state">
              <ProgressRing
                progress={75}
                size={120}
                color="quantum"
                label="Analyzing"
                sublabel="Network Patterns"
              />
              <div className="discovering-info">
                <h4>
                  <Zap size={20} className="animate-pulse" />
                  Quantum Community Detection
                </h4>
                <p>Finding collusion networks using QUBO-based modularity maximization...</p>
              </div>
            </div>
          ) : rings ? (
            <NetworkGraph
              nodes={rings.nodes || []}
              links={rings.links || []}
              width={800}
              height={500}
              selectedNode={selectedNode}
              onNodeClick={setSelectedNode}
              showLabels={true}
              animated={true}
            />
          ) : (
            <div className="empty-graph">
              <Network size={48} />
              <p>Click "Run Discovery" to detect collusion networks</p>
            </div>
          )}
        </Card>

        {/* Side Panel */}
        <div className="side-panel">
          {/* Communities List */}
          <Card className="communities-card">
            <div className="card-header">
              <h4>Detected Communities</h4>
              {rings && (
                <span className="modularity">
                  Modularity: {rings.modularity_score?.toFixed(2)}
                </span>
              )}
            </div>

            <div className="communities-list">
              {rings?.communities?.map((community, index) => {
                const riskInfo = getRiskLabel(community.total_risk / community.member_count);
                return (
                  <motion.div
                    key={community.id}
                    className={`community-item ${selectedCommunity === community.id ? 'selected' : ''}`}
                    onClick={() => setSelectedCommunity(community.id === selectedCommunity ? null : community.id)}
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: index * 0.1 }}
                    whileHover={{ x: 4 }}
                  >
                    <div
                      className="community-color"
                      style={{ background: getCommunityColor(community.id) }}
                    />
                    <div className="community-info">
                      <div className="community-header">
                        <span className="community-name">{community.name}</span>
                        <Badge variant={riskInfo.variant} size="sm">{riskInfo.label}</Badge>
                      </div>
                      <div className="community-stats">
                        <span>
                          <Users size={12} />
                          {community.member_count} members
                        </span>
                        <span>
                          <AlertTriangle size={12} />
                          Risk: {(community.total_risk / community.member_count * 100).toFixed(0)}%
                        </span>
                      </div>
                    </div>
                    <ChevronRight size={16} className="chevron" />
                  </motion.div>
                );
              })}
            </div>
          </Card>

          {/* Node/Community Details */}
          <AnimatePresence mode="wait">
            {selectedNode ? (
              <motion.div
                key="node-details"
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -20 }}
              >
                <Card className="details-card">
                  <div className="card-header">
                    <h4>Node Details</h4>
                    <Badge variant={getRiskLabel(selectedNode.risk).variant}>
                      {getRiskLabel(selectedNode.risk).label}
                    </Badge>
                  </div>

                  <div className="node-details">
                    <div className="detail-row">
                      <span className="label">ID</span>
                      <span className="value mono">{selectedNode.id}</span>
                    </div>
                    <div className="detail-row">
                      <span className="label">Label</span>
                      <span className="value">{selectedNode.label}</span>
                    </div>
                    <div className="detail-row">
                      <span className="label">Community</span>
                      <span className="value">
                        <span
                          className="community-dot"
                          style={{ background: getCommunityColor(selectedNode.community) }}
                        />
                        Group {selectedNode.community + 1}
                      </span>
                    </div>
                    <div className="detail-row">
                      <span className="label">Risk Score</span>
                      <span className="value risk-value">{(selectedNode.risk * 100).toFixed(0)}%</span>
                    </div>
                  </div>

                  <div className="detail-actions">
                    <Button variant="secondary" size="sm" icon={FileText}>
                      View Full Profile
                    </Button>
                  </div>
                </Card>
              </motion.div>
            ) : selectedCommunity !== null ? (
              <motion.div
                key="community-details"
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -20 }}
              >
                <Card className="details-card">
                  <div className="card-header">
                    <h4>Community Evidence</h4>
                  </div>

                  {rings?.communities?.find(c => c.id === selectedCommunity) && (
                    <div className="evidence-section">
                      <p className="evidence-intro">
                        Suspicious patterns detected in this network:
                      </p>
                      <div className="evidence-list">
                        {rings.communities
                          .find(c => c.id === selectedCommunity)
                          .evidence.map((evidence, i) => (
                            <div key={i} className="evidence-item">
                              <Shield size={14} />
                              <span>{evidence}</span>
                            </div>
                          ))}
                      </div>

                      <div className="community-members">
                        <h5>Members</h5>
                        <div className="members-list">
                          {rings.nodes
                            .filter(n => n.community === selectedCommunity)
                            .map(node => (
                              <div
                                key={node.id}
                                className="member-chip"
                                onClick={() => setSelectedNode(node)}
                              >
                                {node.label}
                              </div>
                            ))}
                        </div>
                      </div>
                    </div>
                  )}
                </Card>
              </motion.div>
            ) : (
              <motion.div
                key="empty-details"
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
              >
                <Card className="details-card empty">
                  <Link2 size={32} />
                  <p>Select a node or community to view details</p>
                </Card>
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      </div>

      <style>{`
        .ring-discovery {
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

        .controls-bar {
          display: flex;
          justify-content: space-between;
          align-items: center;
        }

        .discovery-status {
          display: flex;
          gap: var(--space-2);
        }

        .main-layout {
          display: grid;
          grid-template-columns: 1fr 360px;
          gap: var(--space-6);
        }

        .graph-card {
          min-height: 500px;
          display: flex;
          align-items: center;
          justify-content: center;
        }

        .discovering-state {
          display: flex;
          flex-direction: column;
          align-items: center;
          gap: var(--space-6);
          padding: var(--space-8);
        }

        .discovering-info {
          text-align: center;
        }

        .discovering-info h4 {
          display: flex;
          align-items: center;
          justify-content: center;
          gap: var(--space-2);
          margin-bottom: var(--space-2);
        }

        .discovering-info p {
          color: var(--color-text-tertiary);
        }

        .empty-graph {
          display: flex;
          flex-direction: column;
          align-items: center;
          gap: var(--space-4);
          color: var(--color-text-muted);
        }

        .side-panel {
          display: flex;
          flex-direction: column;
          gap: var(--space-4);
        }

        .communities-card,
        .details-card {
          padding: var(--space-5);
        }

        .card-header {
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: var(--space-4);
        }

        .card-header h4 {
          font-size: var(--text-base);
          margin: 0;
        }

        .modularity {
          font-size: var(--text-xs);
          color: var(--color-accent-quantum-light);
          padding: var(--space-1) var(--space-2);
          background: rgba(124, 58, 237, 0.1);
          border-radius: var(--radius-md);
        }

        .communities-list {
          display: flex;
          flex-direction: column;
          gap: var(--space-2);
        }

        .community-item {
          display: flex;
          align-items: center;
          gap: var(--space-3);
          padding: var(--space-3);
          background: var(--color-bg-glass);
          border: 1px solid transparent;
          border-radius: var(--radius-lg);
          cursor: pointer;
          transition: all var(--transition-fast);
        }

        .community-item:hover {
          background: var(--color-bg-card-hover);
          border-color: var(--color-border-primary);
        }

        .community-item.selected {
          border-color: var(--color-accent-quantum);
          background: rgba(124, 58, 237, 0.1);
        }

        .community-color {
          width: 8px;
          height: 40px;
          border-radius: var(--radius-sm);
        }

        .community-info {
          flex: 1;
          min-width: 0;
        }

        .community-header {
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: var(--space-1);
        }

        .community-name {
          font-weight: var(--font-medium);
          font-size: var(--text-sm);
        }

        .community-stats {
          display: flex;
          gap: var(--space-3);
          font-size: var(--text-xs);
          color: var(--color-text-muted);
        }

        .community-stats span {
          display: flex;
          align-items: center;
          gap: var(--space-1);
        }

        .chevron {
          color: var(--color-text-muted);
          transition: transform var(--transition-fast);
        }

        .community-item.selected .chevron {
          transform: rotate(90deg);
        }

        .details-card.empty {
          display: flex;
          flex-direction: column;
          align-items: center;
          justify-content: center;
          min-height: 200px;
          color: var(--color-text-muted);
          gap: var(--space-3);
        }

        .node-details {
          display: flex;
          flex-direction: column;
          gap: var(--space-3);
          margin-bottom: var(--space-4);
        }

        .detail-row {
          display: flex;
          justify-content: space-between;
          align-items: center;
        }

        .detail-row .label {
          font-size: var(--text-sm);
          color: var(--color-text-muted);
        }

        .detail-row .value {
          font-size: var(--text-sm);
          font-weight: var(--font-medium);
          display: flex;
          align-items: center;
          gap: var(--space-2);
        }

        .detail-row .value.mono {
          font-family: monospace;
          color: var(--color-accent-cyan);
        }

        .detail-row .value.risk-value {
          color: var(--color-accent-warning);
        }

        .community-dot {
          width: 10px;
          height: 10px;
          border-radius: 50%;
        }

        .detail-actions {
          padding-top: var(--space-4);
          border-top: 1px solid var(--color-border-secondary);
        }

        .evidence-intro {
          font-size: var(--text-sm);
          color: var(--color-text-secondary);
          margin-bottom: var(--space-3);
        }

        .evidence-list {
          display: flex;
          flex-direction: column;
          gap: var(--space-2);
          margin-bottom: var(--space-4);
        }

        .evidence-item {
          display: flex;
          align-items: center;
          gap: var(--space-2);
          padding: var(--space-2) var(--space-3);
          background: rgba(245, 158, 11, 0.1);
          border: 1px solid rgba(245, 158, 11, 0.2);
          border-radius: var(--radius-md);
          font-size: var(--text-sm);
          color: var(--color-accent-warning-light);
        }

        .community-members h5 {
          font-size: var(--text-sm);
          margin-bottom: var(--space-2);
        }

        .members-list {
          display: flex;
          flex-wrap: wrap;
          gap: var(--space-2);
        }

        .member-chip {
          padding: var(--space-1) var(--space-2);
          background: var(--color-bg-tertiary);
          border: 1px solid var(--color-border-primary);
          border-radius: var(--radius-md);
          font-size: var(--text-xs);
          cursor: pointer;
          transition: all var(--transition-fast);
        }

        .member-chip:hover {
          background: var(--color-bg-card-hover);
          border-color: var(--color-accent-quantum);
        }

        @media (max-width: 1024px) {
          .main-layout {
            grid-template-columns: 1fr;
          }

          .side-panel {
            flex-direction: row;
            flex-wrap: wrap;
          }

          .communities-card,
          .details-card {
            flex: 1;
            min-width: 300px;
          }
        }
      `}</style>
    </div>
  );
}
