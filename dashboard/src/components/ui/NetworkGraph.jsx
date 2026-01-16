import { useEffect, useRef, useState } from 'react';
import { motion } from 'framer-motion';

const COLORS = [
  '#7c3aed', // quantum purple
  '#06b6d4', // cyan
  '#10b981', // success green
  '#f59e0b', // warning orange
  '#ef4444', // danger red
  '#d4af37', // gold
  '#ec4899', // pink
  '#8b5cf6'  // violet
];

export default function NetworkGraph({
  nodes = [],
  links = [],
  width = 600,
  height = 400,
  onNodeClick,
  selectedNode,
  showLabels = true,
  animated = true
}) {
  const svgRef = useRef(null);
  const [positions, setPositions] = useState([]);
  const [hoveredNode, setHoveredNode] = useState(null);

  useEffect(() => {
    if (!nodes.length) return;

    // Simple force-directed layout simulation
    const newPositions = nodes.map((node, i) => {
      const angle = (2 * Math.PI * i) / nodes.length;
      const radius = Math.min(width, height) * 0.35;
      const community = node.community || 0;
      const communityOffset = community * 0.2;

      return {
        id: node.id,
        x: width / 2 + Math.cos(angle + communityOffset) * radius * (0.7 + Math.random() * 0.3),
        y: height / 2 + Math.sin(angle + communityOffset) * radius * (0.7 + Math.random() * 0.3),
        vx: 0,
        vy: 0
      };
    });

    // Run simple simulation
    const iterations = 50;
    for (let iter = 0; iter < iterations; iter++) {
      // Repulsion between nodes
      for (let i = 0; i < newPositions.length; i++) {
        for (let j = i + 1; j < newPositions.length; j++) {
          const dx = newPositions[j].x - newPositions[i].x;
          const dy = newPositions[j].y - newPositions[i].y;
          const dist = Math.sqrt(dx * dx + dy * dy) || 1;
          const force = 1000 / (dist * dist);

          newPositions[i].vx -= (dx / dist) * force;
          newPositions[i].vy -= (dy / dist) * force;
          newPositions[j].vx += (dx / dist) * force;
          newPositions[j].vy += (dy / dist) * force;
        }
      }

      // Attraction along links
      links.forEach(link => {
        const source = newPositions.find(p => p.id === link.source);
        const target = newPositions.find(p => p.id === link.target);
        if (!source || !target) return;

        const dx = target.x - source.x;
        const dy = target.y - source.y;
        const dist = Math.sqrt(dx * dx + dy * dy) || 1;
        const force = (dist - 100) * 0.05;

        source.vx += (dx / dist) * force;
        source.vy += (dy / dist) * force;
        target.vx -= (dx / dist) * force;
        target.vy -= (dy / dist) * force;
      });

      // Center gravity
      newPositions.forEach(pos => {
        pos.vx += (width / 2 - pos.x) * 0.01;
        pos.vy += (height / 2 - pos.y) * 0.01;
      });

      // Apply velocities with damping
      newPositions.forEach(pos => {
        pos.x += pos.vx * 0.5;
        pos.y += pos.vy * 0.5;
        pos.vx *= 0.9;
        pos.vy *= 0.9;

        // Boundary constraints
        pos.x = Math.max(50, Math.min(width - 50, pos.x));
        pos.y = Math.max(50, Math.min(height - 50, pos.y));
      });
    }

    setPositions(newPositions);
  }, [nodes, links, width, height]);

  const getNodePosition = (nodeId) => {
    return positions.find(p => p.id === nodeId) || { x: width / 2, y: height / 2 };
  };

  const getNodeColor = (node) => {
    if (node.community !== undefined) {
      return COLORS[node.community % COLORS.length];
    }
    return COLORS[0];
  };

  const getNodeSize = (node) => {
    const baseSize = 20;
    const riskMultiplier = node.risk || 0.5;
    return baseSize + riskMultiplier * 15;
  };

  return (
    <div className="network-graph-container">
      <svg
        ref={svgRef}
        width={width}
        height={height}
        className="network-graph"
      >
        <defs>
          <filter id="glow">
            <feGaussianBlur stdDeviation="3" result="coloredBlur" />
            <feMerge>
              <feMergeNode in="coloredBlur" />
              <feMergeNode in="SourceGraphic" />
            </feMerge>
          </filter>
          {COLORS.map((color, i) => (
            <linearGradient key={i} id={`nodeGradient${i}`} x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stopColor={color} />
              <stop offset="100%" stopColor={color} stopOpacity="0.6" />
            </linearGradient>
          ))}
        </defs>

        {/* Links */}
        <g className="links">
          {links.map((link, i) => {
            const source = getNodePosition(link.source);
            const target = getNodePosition(link.target);
            const isHighlighted = hoveredNode === link.source || hoveredNode === link.target;

            return (
              <motion.line
                key={i}
                x1={source.x}
                y1={source.y}
                x2={target.x}
                y2={target.y}
                className={`link ${isHighlighted ? 'highlighted' : ''}`}
                initial={animated ? { pathLength: 0, opacity: 0 } : {}}
                animate={{ pathLength: 1, opacity: isHighlighted ? 0.8 : 0.3 }}
                transition={{ duration: 0.5, delay: i * 0.02 }}
                style={{
                  stroke: isHighlighted ? '#7c3aed' : 'rgba(255, 255, 255, 0.2)',
                  strokeWidth: isHighlighted ? 2 : 1
                }}
              />
            );
          })}
        </g>

        {/* Nodes */}
        <g className="nodes">
          {nodes.map((node, i) => {
            const pos = getNodePosition(node.id);
            const color = getNodeColor(node);
            const size = getNodeSize(node);
            const isSelected = selectedNode?.id === node.id;
            const isHovered = hoveredNode === node.id;

            return (
              <g key={node.id} className="node-group">
                {/* Glow effect for selected/hovered */}
                {(isSelected || isHovered) && (
                  <motion.circle
                    cx={pos.x}
                    cy={pos.y}
                    r={size + 8}
                    fill="none"
                    stroke={color}
                    strokeWidth={2}
                    opacity={0.5}
                    initial={{ scale: 0 }}
                    animate={{ scale: 1 }}
                    filter="url(#glow)"
                  />
                )}

                <motion.circle
                  cx={pos.x}
                  cy={pos.y}
                  r={size}
                  fill={`url(#nodeGradient${(node.community || 0) % COLORS.length})`}
                  stroke={isSelected ? '#fff' : color}
                  strokeWidth={isSelected ? 3 : 2}
                  className="node"
                  initial={animated ? { scale: 0, opacity: 0 } : {}}
                  animate={{ scale: 1, opacity: 1 }}
                  transition={{ duration: 0.3, delay: i * 0.03 }}
                  whileHover={{ scale: 1.2 }}
                  onClick={() => onNodeClick?.(node)}
                  onMouseEnter={() => setHoveredNode(node.id)}
                  onMouseLeave={() => setHoveredNode(null)}
                  style={{ cursor: onNodeClick ? 'pointer' : 'default' }}
                />

                {showLabels && (
                  <motion.text
                    x={pos.x}
                    y={pos.y + size + 16}
                    textAnchor="middle"
                    className="node-label"
                    initial={animated ? { opacity: 0 } : {}}
                    animate={{ opacity: isHovered || isSelected ? 1 : 0.7 }}
                    transition={{ duration: 0.2 }}
                  >
                    {node.label || node.id}
                  </motion.text>
                )}
              </g>
            );
          })}
        </g>
      </svg>

      {/* Legend */}
      <div className="graph-legend">
        <span className="legend-title">Communities</span>
        <div className="legend-items">
          {[...new Set(nodes.map(n => n.community))].filter(c => c !== undefined).map(community => (
            <div key={community} className="legend-item">
              <span
                className="legend-dot"
                style={{ background: COLORS[community % COLORS.length] }}
              />
              <span>Group {community + 1}</span>
            </div>
          ))}
        </div>
      </div>

      <style>{`
        .network-graph-container {
          position: relative;
          background: var(--color-bg-card);
          border: 1px solid var(--color-border-primary);
          border-radius: var(--radius-xl);
          overflow: hidden;
        }

        .network-graph {
          display: block;
        }

        .link {
          transition: all var(--transition-fast);
        }

        .link.highlighted {
          filter: url(#glow);
        }

        .node {
          transition: all var(--transition-fast);
        }

        .node-label {
          font-size: 11px;
          fill: var(--color-text-secondary);
          pointer-events: none;
        }

        .graph-legend {
          position: absolute;
          bottom: var(--space-4);
          left: var(--space-4);
          background: rgba(10, 10, 15, 0.9);
          border: 1px solid var(--color-border-secondary);
          border-radius: var(--radius-lg);
          padding: var(--space-3);
        }

        .legend-title {
          font-size: var(--text-xs);
          color: var(--color-text-muted);
          text-transform: uppercase;
          letter-spacing: 0.05em;
          display: block;
          margin-bottom: var(--space-2);
        }

        .legend-items {
          display: flex;
          flex-direction: column;
          gap: var(--space-1);
        }

        .legend-item {
          display: flex;
          align-items: center;
          gap: var(--space-2);
          font-size: var(--text-xs);
          color: var(--color-text-secondary);
        }

        .legend-dot {
          width: 10px;
          height: 10px;
          border-radius: 50%;
        }
      `}</style>
    </div>
  );
}
