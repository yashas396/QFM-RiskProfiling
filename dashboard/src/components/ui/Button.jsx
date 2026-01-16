import { motion } from 'framer-motion';

export default function Button({
  children,
  variant = 'primary',
  size = 'md',
  icon: Icon,
  iconPosition = 'left',
  loading = false,
  disabled = false,
  fullWidth = false,
  onClick,
  type = 'button',
  className = '',
  ...props
}) {
  const variants = {
    primary: 'btn-primary',
    secondary: 'btn-secondary',
    ghost: 'btn-ghost',
    danger: 'btn-danger',
    success: 'btn-success',
    outline: 'btn-outline'
  };

  const sizes = {
    sm: 'btn-sm',
    md: 'btn-md',
    lg: 'btn-lg'
  };

  return (
    <motion.button
      type={type}
      className={`btn ${variants[variant]} ${sizes[size]} ${fullWidth ? 'full-width' : ''} ${className}`}
      onClick={onClick}
      disabled={disabled || loading}
      whileHover={!disabled && !loading ? { scale: 1.02 } : {}}
      whileTap={!disabled && !loading ? { scale: 0.98 } : {}}
      {...props}
    >
      {loading ? (
        <span className="btn-loader" />
      ) : (
        <>
          {Icon && iconPosition === 'left' && <Icon size={size === 'sm' ? 14 : size === 'lg' ? 20 : 16} />}
          {children && <span>{children}</span>}
          {Icon && iconPosition === 'right' && <Icon size={size === 'sm' ? 14 : size === 'lg' ? 20 : 16} />}
        </>
      )}

      <style>{`
        .btn {
          display: inline-flex;
          align-items: center;
          justify-content: center;
          gap: var(--space-2);
          font-family: inherit;
          font-weight: var(--font-medium);
          border-radius: var(--radius-lg);
          cursor: pointer;
          transition: all var(--transition-fast);
          border: none;
          white-space: nowrap;
        }

        .btn:disabled {
          opacity: 0.5;
          cursor: not-allowed;
        }

        .btn.full-width {
          width: 100%;
        }

        /* Sizes */
        .btn-sm {
          height: 32px;
          padding: 0 var(--space-3);
          font-size: var(--text-xs);
        }

        .btn-md {
          height: 40px;
          padding: 0 var(--space-4);
          font-size: var(--text-sm);
        }

        .btn-lg {
          height: 48px;
          padding: 0 var(--space-6);
          font-size: var(--text-base);
        }

        /* Variants */
        .btn-primary {
          background: var(--gradient-quantum);
          color: white;
          box-shadow: var(--shadow-quantum);
        }

        .btn-primary:hover:not(:disabled) {
          box-shadow: 0 0 30px rgba(124, 58, 237, 0.5);
        }

        .btn-secondary {
          background: var(--color-bg-tertiary);
          color: var(--color-text-primary);
          border: 1px solid var(--color-border-primary);
        }

        .btn-secondary:hover:not(:disabled) {
          background: var(--color-bg-card-hover);
          border-color: var(--color-accent-quantum);
        }

        .btn-ghost {
          background: transparent;
          color: var(--color-text-secondary);
        }

        .btn-ghost:hover:not(:disabled) {
          background: var(--color-bg-glass);
          color: var(--color-text-primary);
        }

        .btn-danger {
          background: var(--gradient-danger);
          color: white;
        }

        .btn-danger:hover:not(:disabled) {
          box-shadow: 0 0 20px rgba(239, 68, 68, 0.4);
        }

        .btn-success {
          background: var(--gradient-success);
          color: white;
        }

        .btn-success:hover:not(:disabled) {
          box-shadow: 0 0 20px rgba(16, 185, 129, 0.4);
        }

        .btn-outline {
          background: transparent;
          color: var(--color-accent-quantum-light);
          border: 1px solid var(--color-accent-quantum);
        }

        .btn-outline:hover:not(:disabled) {
          background: rgba(124, 58, 237, 0.1);
        }

        /* Loader */
        .btn-loader {
          width: 16px;
          height: 16px;
          border: 2px solid rgba(255, 255, 255, 0.3);
          border-top-color: white;
          border-radius: 50%;
          animation: spin 0.8s linear infinite;
        }
      `}</style>
    </motion.button>
  );
}
