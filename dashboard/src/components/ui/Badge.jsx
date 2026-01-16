export default function Badge({
  children,
  variant = 'default',
  size = 'md',
  dot = false,
  pulse = false,
  className = ''
}) {
  const variants = {
    default: 'badge-default',
    critical: 'badge-critical',
    high: 'badge-high',
    medium: 'badge-medium',
    low: 'badge-low',
    success: 'badge-success',
    warning: 'badge-warning',
    info: 'badge-info',
    quantum: 'badge-quantum'
  };

  const sizes = {
    sm: 'badge-sm',
    md: 'badge-md',
    lg: 'badge-lg'
  };

  return (
    <span className={`badge ${variants[variant]} ${sizes[size]} ${className}`}>
      {dot && <span className={`badge-dot ${pulse ? 'pulse' : ''}`} />}
      {children}

      <style>{`
        .badge {
          display: inline-flex;
          align-items: center;
          gap: var(--space-1);
          font-weight: var(--font-medium);
          border-radius: var(--radius-full);
          white-space: nowrap;
        }

        /* Sizes */
        .badge-sm {
          padding: 2px var(--space-2);
          font-size: 10px;
        }

        .badge-md {
          padding: var(--space-1) var(--space-3);
          font-size: var(--text-xs);
        }

        .badge-lg {
          padding: var(--space-2) var(--space-4);
          font-size: var(--text-sm);
        }

        /* Variants */
        .badge-default {
          background: var(--color-bg-tertiary);
          color: var(--color-text-secondary);
          border: 1px solid var(--color-border-primary);
        }

        .badge-critical {
          background: rgba(239, 68, 68, 0.15);
          color: var(--color-accent-danger-light);
          border: 1px solid rgba(239, 68, 68, 0.3);
        }

        .badge-high {
          background: rgba(245, 158, 11, 0.15);
          color: var(--color-accent-warning-light);
          border: 1px solid rgba(245, 158, 11, 0.3);
        }

        .badge-medium {
          background: rgba(6, 182, 212, 0.15);
          color: var(--color-accent-cyan-light);
          border: 1px solid rgba(6, 182, 212, 0.3);
        }

        .badge-low {
          background: rgba(16, 185, 129, 0.15);
          color: var(--color-accent-success-light);
          border: 1px solid rgba(16, 185, 129, 0.3);
        }

        .badge-success {
          background: rgba(16, 185, 129, 0.15);
          color: var(--color-accent-success-light);
          border: 1px solid rgba(16, 185, 129, 0.3);
        }

        .badge-warning {
          background: rgba(245, 158, 11, 0.15);
          color: var(--color-accent-warning-light);
          border: 1px solid rgba(245, 158, 11, 0.3);
        }

        .badge-info {
          background: rgba(6, 182, 212, 0.15);
          color: var(--color-accent-cyan-light);
          border: 1px solid rgba(6, 182, 212, 0.3);
        }

        .badge-quantum {
          background: rgba(124, 58, 237, 0.15);
          color: var(--color-accent-quantum-light);
          border: 1px solid rgba(124, 58, 237, 0.3);
        }

        /* Dot */
        .badge-dot {
          width: 6px;
          height: 6px;
          border-radius: 50%;
          background: currentColor;
        }

        .badge-dot.pulse {
          animation: pulse 2s ease-in-out infinite;
        }
      `}</style>
    </span>
  );
}
