import { motion } from 'framer-motion';

export default function Card({
  children,
  className = '',
  hover = true,
  gradient = false,
  glow = false,
  padding = 'normal',
  ...props
}) {
  const paddingStyles = {
    none: '0',
    small: 'var(--space-4)',
    normal: 'var(--space-6)',
    large: 'var(--space-8)'
  };

  return (
    <motion.div
      className={`card ${className} ${gradient ? 'gradient' : ''} ${glow ? 'glow' : ''}`}
      whileHover={hover ? { y: -4, scale: 1.01 } : {}}
      transition={{ duration: 0.2 }}
      {...props}
    >
      {children}

      <style>{`
        .card {
          background: var(--color-bg-card);
          backdrop-filter: blur(20px);
          -webkit-backdrop-filter: blur(20px);
          border: 1px solid var(--color-border-primary);
          border-radius: var(--radius-xl);
          padding: ${paddingStyles[padding]};
          transition: all var(--transition-base);
        }

        .card:hover {
          border-color: var(--color-border-accent);
          background: var(--color-bg-card-hover);
        }

        .card.gradient {
          background: var(--gradient-card);
        }

        .card.glow {
          box-shadow: var(--shadow-glow);
        }

        .card.glow:hover {
          box-shadow: 0 0 30px rgba(124, 58, 237, 0.5), 0 0 60px rgba(6, 182, 212, 0.3);
        }
      `}</style>
    </motion.div>
  );
}
