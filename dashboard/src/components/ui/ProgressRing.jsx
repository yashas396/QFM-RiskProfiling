import { motion } from 'framer-motion';

export default function ProgressRing({
  progress = 0,
  size = 120,
  strokeWidth = 8,
  color = 'quantum',
  showValue = true,
  label,
  sublabel,
  animated = true
}) {
  const radius = (size - strokeWidth) / 2;
  const circumference = radius * 2 * Math.PI;
  const offset = circumference - (progress / 100) * circumference;

  const colorMap = {
    quantum: {
      gradient: ['#7c3aed', '#06b6d4'],
      glow: 'rgba(124, 58, 237, 0.4)'
    },
    success: {
      gradient: ['#10b981', '#06b6d4'],
      glow: 'rgba(16, 185, 129, 0.4)'
    },
    warning: {
      gradient: ['#f59e0b', '#ef4444'],
      glow: 'rgba(245, 158, 11, 0.4)'
    },
    danger: {
      gradient: ['#ef4444', '#dc2626'],
      glow: 'rgba(239, 68, 68, 0.4)'
    },
    cyan: {
      gradient: ['#06b6d4', '#7c3aed'],
      glow: 'rgba(6, 182, 212, 0.4)'
    }
  };

  const colors = colorMap[color] || colorMap.quantum;
  const gradientId = `progress-gradient-${color}-${Math.random().toString(36).substr(2, 9)}`;

  return (
    <div className="progress-ring-container">
      <svg width={size} height={size} className="progress-ring">
        <defs>
          <linearGradient id={gradientId} x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stopColor={colors.gradient[0]} />
            <stop offset="100%" stopColor={colors.gradient[1]} />
          </linearGradient>
          <filter id={`glow-${gradientId}`}>
            <feGaussianBlur stdDeviation="3" result="coloredBlur" />
            <feMerge>
              <feMergeNode in="coloredBlur" />
              <feMergeNode in="SourceGraphic" />
            </feMerge>
          </filter>
        </defs>

        {/* Background circle */}
        <circle
          className="progress-ring-bg"
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke="rgba(255, 255, 255, 0.05)"
          strokeWidth={strokeWidth}
        />

        {/* Progress circle */}
        <motion.circle
          className="progress-ring-progress"
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke={`url(#${gradientId})`}
          strokeWidth={strokeWidth}
          strokeLinecap="round"
          strokeDasharray={circumference}
          initial={{ strokeDashoffset: circumference }}
          animate={{ strokeDashoffset: offset }}
          transition={animated ? { duration: 1.5, ease: 'easeOut' } : { duration: 0 }}
          transform={`rotate(-90 ${size / 2} ${size / 2})`}
          filter={`url(#glow-${gradientId})`}
        />
      </svg>

      {showValue && (
        <div className="progress-ring-content">
          <motion.span
            className="progress-value"
            initial={{ opacity: 0, scale: 0.5 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ delay: 0.3, duration: 0.5 }}
          >
            {Math.round(progress)}%
          </motion.span>
          {label && <span className="progress-label">{label}</span>}
          {sublabel && <span className="progress-sublabel">{sublabel}</span>}
        </div>
      )}

      <style>{`
        .progress-ring-container {
          position: relative;
          display: inline-flex;
          align-items: center;
          justify-content: center;
        }

        .progress-ring {
          transform: rotate(-90deg);
        }

        .progress-ring-content {
          position: absolute;
          display: flex;
          flex-direction: column;
          align-items: center;
          justify-content: center;
          text-align: center;
        }

        .progress-value {
          font-family: var(--font-display);
          font-size: ${size * 0.2}px;
          font-weight: var(--font-bold);
          color: var(--color-text-primary);
          line-height: 1;
        }

        .progress-label {
          font-size: ${Math.max(size * 0.1, 10)}px;
          color: var(--color-text-secondary);
          margin-top: var(--space-1);
        }

        .progress-sublabel {
          font-size: ${Math.max(size * 0.08, 9)}px;
          color: var(--color-text-muted);
        }
      `}</style>
    </div>
  );
}
