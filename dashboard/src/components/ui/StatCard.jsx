import { motion } from 'framer-motion';
import { TrendingUp, TrendingDown, Minus } from 'lucide-react';

export default function StatCard({
  title,
  value,
  subtitle,
  icon: Icon,
  trend,
  trendValue,
  color = 'quantum',
  loading = false
}) {
  const colorMap = {
    quantum: {
      bg: 'rgba(124, 58, 237, 0.1)',
      border: 'rgba(124, 58, 237, 0.3)',
      text: 'var(--color-accent-quantum-light)',
      gradient: 'var(--gradient-quantum)'
    },
    success: {
      bg: 'rgba(16, 185, 129, 0.1)',
      border: 'rgba(16, 185, 129, 0.3)',
      text: 'var(--color-accent-success)',
      gradient: 'var(--gradient-success)'
    },
    warning: {
      bg: 'rgba(245, 158, 11, 0.1)',
      border: 'rgba(245, 158, 11, 0.3)',
      text: 'var(--color-accent-warning)',
      gradient: 'var(--gradient-warning)'
    },
    danger: {
      bg: 'rgba(239, 68, 68, 0.1)',
      border: 'rgba(239, 68, 68, 0.3)',
      text: 'var(--color-accent-danger)',
      gradient: 'var(--gradient-danger)'
    },
    cyan: {
      bg: 'rgba(6, 182, 212, 0.1)',
      border: 'rgba(6, 182, 212, 0.3)',
      text: 'var(--color-accent-cyan)',
      gradient: 'linear-gradient(135deg, #06b6d4, #7c3aed)'
    }
  };

  const colors = colorMap[color] || colorMap.quantum;

  const getTrendIcon = () => {
    if (trend === 'up') return <TrendingUp size={14} />;
    if (trend === 'down') return <TrendingDown size={14} />;
    return <Minus size={14} />;
  };

  const getTrendClass = () => {
    if (trend === 'up') return 'trend-up';
    if (trend === 'down') return 'trend-down';
    return 'trend-neutral';
  };

  if (loading) {
    return (
      <div className="stat-card loading">
        <div className="skeleton stat-icon-skeleton" />
        <div className="stat-content">
          <div className="skeleton stat-title-skeleton" />
          <div className="skeleton stat-value-skeleton" />
          <div className="skeleton stat-subtitle-skeleton" />
        </div>
        <style>{`
          .stat-card.loading {
            background: var(--color-bg-card);
            border: 1px solid var(--color-border-primary);
            border-radius: var(--radius-xl);
            padding: var(--space-6);
            display: flex;
            gap: var(--space-4);
          }
          .stat-icon-skeleton {
            width: 56px;
            height: 56px;
            border-radius: var(--radius-lg);
          }
          .stat-title-skeleton {
            width: 80px;
            height: 14px;
            margin-bottom: var(--space-2);
          }
          .stat-value-skeleton {
            width: 120px;
            height: 32px;
            margin-bottom: var(--space-2);
          }
          .stat-subtitle-skeleton {
            width: 100px;
            height: 14px;
          }
        `}</style>
      </div>
    );
  }

  return (
    <motion.div
      className="stat-card"
      whileHover={{ y: -4, scale: 1.02 }}
      transition={{ duration: 0.2 }}
      style={{
        '--card-bg': colors.bg,
        '--card-border': colors.border,
        '--card-text': colors.text,
        '--card-gradient': colors.gradient
      }}
    >
      <div className="stat-icon-container">
        <div className="stat-icon">
          {Icon && <Icon size={24} />}
        </div>
      </div>

      <div className="stat-content">
        <span className="stat-title">{title}</span>
        <div className="stat-value-row">
          <span className="stat-value">{value}</span>
          {trendValue && (
            <span className={`stat-trend ${getTrendClass()}`}>
              {getTrendIcon()}
              <span>{trendValue}</span>
            </span>
          )}
        </div>
        {subtitle && <span className="stat-subtitle">{subtitle}</span>}
      </div>

      <style>{`
        .stat-card {
          background: var(--color-bg-card);
          backdrop-filter: blur(20px);
          border: 1px solid var(--color-border-primary);
          border-radius: var(--radius-xl);
          padding: var(--space-6);
          display: flex;
          gap: var(--space-4);
          position: relative;
          overflow: hidden;
          transition: all var(--transition-base);
        }

        .stat-card::before {
          content: '';
          position: absolute;
          top: 0;
          left: 0;
          right: 0;
          height: 3px;
          background: var(--card-gradient);
          opacity: 0;
          transition: opacity var(--transition-base);
        }

        .stat-card:hover {
          border-color: var(--card-border);
          background: var(--color-bg-card-hover);
        }

        .stat-card:hover::before {
          opacity: 1;
        }

        .stat-icon-container {
          flex-shrink: 0;
        }

        .stat-icon {
          width: 56px;
          height: 56px;
          background: var(--card-bg);
          border: 1px solid var(--card-border);
          border-radius: var(--radius-lg);
          display: flex;
          align-items: center;
          justify-content: center;
          color: var(--card-text);
        }

        .stat-content {
          display: flex;
          flex-direction: column;
          min-width: 0;
        }

        .stat-title {
          font-size: var(--text-sm);
          color: var(--color-text-tertiary);
          margin-bottom: var(--space-1);
        }

        .stat-value-row {
          display: flex;
          align-items: center;
          gap: var(--space-3);
        }

        .stat-value {
          font-family: var(--font-display);
          font-size: var(--text-2xl);
          font-weight: var(--font-bold);
          color: var(--color-text-primary);
        }

        .stat-trend {
          display: flex;
          align-items: center;
          gap: var(--space-1);
          font-size: var(--text-xs);
          font-weight: var(--font-medium);
          padding: var(--space-1) var(--space-2);
          border-radius: var(--radius-full);
        }

        .stat-trend.trend-up {
          color: var(--color-accent-success);
          background: rgba(16, 185, 129, 0.1);
        }

        .stat-trend.trend-down {
          color: var(--color-accent-danger);
          background: rgba(239, 68, 68, 0.1);
        }

        .stat-trend.trend-neutral {
          color: var(--color-text-tertiary);
          background: var(--color-bg-glass);
        }

        .stat-subtitle {
          font-size: var(--text-xs);
          color: var(--color-text-muted);
          margin-top: var(--space-1);
        }
      `}</style>
    </motion.div>
  );
}
