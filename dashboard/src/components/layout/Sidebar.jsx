import { useState } from 'react';
import { NavLink, useLocation } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import {
  LayoutDashboard,
  FileText,
  Building2,
  Target,
  Network,
  Atom,
  Settings,
  ChevronLeft,
  ChevronRight,
  Shield
} from 'lucide-react';

const menuItems = [
  { path: '/', icon: LayoutDashboard, label: 'Dashboard' },
  { path: '/claims', icon: FileText, label: 'Claims Scoring' },
  { path: '/providers', icon: Building2, label: 'Provider Risk' },
  { path: '/audit', icon: Target, label: 'Audit Optimization' },
  { path: '/rings', icon: Network, label: 'Ring Discovery' },
  { path: '/quantum', icon: Atom, label: 'Quantum Metrics' },
  { path: '/settings', icon: Settings, label: 'Settings' }
];

export default function Sidebar({ collapsed, onToggle }) {
  const location = useLocation();

  return (
    <motion.aside
      className="sidebar"
      initial={false}
      animate={{ width: collapsed ? 72 : 260 }}
      transition={{ duration: 0.3, ease: 'easeInOut' }}
    >
      <div className="sidebar-header">
        <motion.div
          className="logo-container"
          animate={{ justifyContent: collapsed ? 'center' : 'flex-start' }}
        >
          <div className="logo-icon">
            <Shield size={24} />
          </div>
          <AnimatePresence>
            {!collapsed && (
              <motion.div
                className="logo-text"
                initial={{ opacity: 0, width: 0 }}
                animate={{ opacity: 1, width: 'auto' }}
                exit={{ opacity: 0, width: 0 }}
                transition={{ duration: 0.2 }}
              >
                <span className="logo-title">PM-JAY</span>
                <span className="logo-subtitle">QFM</span>
              </motion.div>
            )}
          </AnimatePresence>
        </motion.div>

        <button className="collapse-btn" onClick={onToggle}>
          {collapsed ? <ChevronRight size={16} /> : <ChevronLeft size={16} />}
        </button>
      </div>

      <nav className="sidebar-nav">
        {menuItems.map((item) => {
          const Icon = item.icon;
          const isActive = location.pathname === item.path;

          return (
            <NavLink
              key={item.path}
              to={item.path}
              className={`nav-item ${isActive ? 'active' : ''}`}
            >
              <motion.div
                className="nav-item-content"
                whileHover={{ x: 4 }}
                transition={{ duration: 0.2 }}
              >
                <div className="nav-icon">
                  <Icon size={20} />
                </div>
                <AnimatePresence>
                  {!collapsed && (
                    <motion.span
                      className="nav-label"
                      initial={{ opacity: 0, width: 0 }}
                      animate={{ opacity: 1, width: 'auto' }}
                      exit={{ opacity: 0, width: 0 }}
                      transition={{ duration: 0.2 }}
                    >
                      {item.label}
                    </motion.span>
                  )}
                </AnimatePresence>
              </motion.div>
              {isActive && (
                <motion.div
                  className="nav-indicator"
                  layoutId="activeIndicator"
                  transition={{ type: 'spring', stiffness: 300, damping: 30 }}
                />
              )}
            </NavLink>
          );
        })}
      </nav>

      <div className="sidebar-footer">
        <div className="quantum-status">
          <div className="status-indicator active" />
          <AnimatePresence>
            {!collapsed && (
              <motion.span
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
              >
                Quantum Ready
              </motion.span>
            )}
          </AnimatePresence>
        </div>
      </div>

      <style>{`
        .sidebar {
          height: 100vh;
          background: linear-gradient(180deg, rgba(20, 20, 30, 0.95) 0%, rgba(10, 10, 15, 0.98) 100%);
          backdrop-filter: blur(20px);
          border-right: 1px solid var(--color-border-primary);
          display: flex;
          flex-direction: column;
          position: fixed;
          left: 0;
          top: 0;
          z-index: var(--z-fixed);
          overflow: hidden;
        }

        .sidebar-header {
          padding: var(--space-4);
          border-bottom: 1px solid var(--color-border-secondary);
          display: flex;
          align-items: center;
          justify-content: space-between;
          min-height: 64px;
        }

        .logo-container {
          display: flex;
          align-items: center;
          gap: var(--space-3);
          overflow: hidden;
        }

        .logo-icon {
          width: 40px;
          height: 40px;
          background: var(--gradient-quantum);
          border-radius: var(--radius-lg);
          display: flex;
          align-items: center;
          justify-content: center;
          color: white;
          flex-shrink: 0;
          box-shadow: var(--shadow-quantum);
        }

        .logo-text {
          display: flex;
          flex-direction: column;
          white-space: nowrap;
          overflow: hidden;
        }

        .logo-title {
          font-family: var(--font-display);
          font-weight: var(--font-bold);
          font-size: var(--text-lg);
          background: var(--gradient-quantum);
          -webkit-background-clip: text;
          -webkit-text-fill-color: transparent;
          background-clip: text;
        }

        .logo-subtitle {
          font-size: var(--text-xs);
          color: var(--color-text-tertiary);
          text-transform: uppercase;
          letter-spacing: 0.1em;
        }

        .collapse-btn {
          width: 28px;
          height: 28px;
          background: var(--color-bg-tertiary);
          border: 1px solid var(--color-border-primary);
          border-radius: var(--radius-md);
          color: var(--color-text-secondary);
          cursor: pointer;
          display: flex;
          align-items: center;
          justify-content: center;
          transition: all var(--transition-fast);
          flex-shrink: 0;
        }

        .collapse-btn:hover {
          background: var(--color-bg-card-hover);
          color: var(--color-text-primary);
          border-color: var(--color-accent-quantum);
        }

        .sidebar-nav {
          flex: 1;
          padding: var(--space-4) var(--space-2);
          display: flex;
          flex-direction: column;
          gap: var(--space-1);
          overflow-y: auto;
        }

        .nav-item {
          position: relative;
          display: flex;
          align-items: center;
          padding: var(--space-3) var(--space-3);
          border-radius: var(--radius-lg);
          color: var(--color-text-secondary);
          text-decoration: none;
          transition: all var(--transition-fast);
          overflow: hidden;
        }

        .nav-item:hover {
          color: var(--color-text-primary);
          background: var(--color-bg-glass);
        }

        .nav-item.active {
          color: var(--color-text-primary);
          background: rgba(124, 58, 237, 0.1);
        }

        .nav-item-content {
          display: flex;
          align-items: center;
          gap: var(--space-3);
          z-index: 1;
        }

        .nav-icon {
          width: 36px;
          height: 36px;
          display: flex;
          align-items: center;
          justify-content: center;
          border-radius: var(--radius-md);
          background: var(--color-bg-glass);
          flex-shrink: 0;
          transition: all var(--transition-fast);
        }

        .nav-item.active .nav-icon {
          background: var(--gradient-quantum);
          box-shadow: var(--shadow-quantum);
        }

        .nav-label {
          font-size: var(--text-sm);
          font-weight: var(--font-medium);
          white-space: nowrap;
        }

        .nav-indicator {
          position: absolute;
          left: 0;
          top: 50%;
          transform: translateY(-50%);
          width: 3px;
          height: 24px;
          background: var(--gradient-quantum);
          border-radius: 0 var(--radius-full) var(--radius-full) 0;
        }

        .sidebar-footer {
          padding: var(--space-4);
          border-top: 1px solid var(--color-border-secondary);
        }

        .quantum-status {
          display: flex;
          align-items: center;
          gap: var(--space-2);
          padding: var(--space-2) var(--space-3);
          background: var(--color-bg-glass);
          border-radius: var(--radius-md);
          font-size: var(--text-xs);
          color: var(--color-text-tertiary);
        }

        .status-indicator {
          width: 8px;
          height: 8px;
          border-radius: 50%;
          background: var(--color-text-muted);
          flex-shrink: 0;
        }

        .status-indicator.active {
          background: var(--color-accent-success);
          box-shadow: 0 0 8px var(--color-accent-success);
          animation: pulse 2s ease-in-out infinite;
        }
      `}</style>
    </motion.aside>
  );
}
