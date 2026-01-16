import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  Search,
  Bell,
  User,
  Atom,
  ChevronDown,
  LogOut,
  Settings,
  HelpCircle
} from 'lucide-react';

export default function Header({ title, subtitle }) {
  const [showNotifications, setShowNotifications] = useState(false);
  const [showProfile, setShowProfile] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');

  const notifications = [
    { id: 1, type: 'alert', message: 'High-risk claim detected: CLM-2024-78456', time: '2m ago' },
    { id: 2, type: 'success', message: 'Audit optimization completed', time: '15m ago' },
    { id: 3, type: 'info', message: 'Quantum solver connected', time: '1h ago' },
    { id: 4, type: 'warning', message: 'Provider PRV-1234 flagged for review', time: '2h ago' }
  ];

  return (
    <header className="header">
      <div className="header-left">
        <div className="page-title">
          <h1>{title}</h1>
          {subtitle && <p>{subtitle}</p>}
        </div>
      </div>

      <div className="header-center">
        <div className="search-container">
          <Search size={18} className="search-icon" />
          <input
            type="text"
            placeholder="Search claims, providers, or run commands..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="search-input"
          />
          <kbd className="search-shortcut">⌘K</kbd>
        </div>
      </div>

      <div className="header-right">
        <div className="quantum-indicator">
          <div className="quantum-dot" />
          <span>Quantum Active</span>
          <Atom size={16} className="quantum-icon" />
        </div>

        <div className="notification-container">
          <button
            className="icon-btn"
            onClick={() => {
              setShowNotifications(!showNotifications);
              setShowProfile(false);
            }}
          >
            <Bell size={20} />
            <span className="notification-badge">4</span>
          </button>

          <AnimatePresence>
            {showNotifications && (
              <motion.div
                className="dropdown notifications-dropdown"
                initial={{ opacity: 0, y: 10, scale: 0.95 }}
                animate={{ opacity: 1, y: 0, scale: 1 }}
                exit={{ opacity: 0, y: 10, scale: 0.95 }}
                transition={{ duration: 0.2 }}
              >
                <div className="dropdown-header">
                  <h4>Notifications</h4>
                  <button className="text-btn">Mark all read</button>
                </div>
                <div className="notifications-list">
                  {notifications.map((notification) => (
                    <div key={notification.id} className={`notification-item ${notification.type}`}>
                      <div className="notification-dot" />
                      <div className="notification-content">
                        <p>{notification.message}</p>
                        <span>{notification.time}</span>
                      </div>
                    </div>
                  ))}
                </div>
                <div className="dropdown-footer">
                  <button className="text-btn">View all notifications</button>
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </div>

        <div className="profile-container">
          <button
            className="profile-btn"
            onClick={() => {
              setShowProfile(!showProfile);
              setShowNotifications(false);
            }}
          >
            <div className="avatar">
              <User size={18} />
            </div>
            <span className="profile-name">Admin</span>
            <ChevronDown size={16} />
          </button>

          <AnimatePresence>
            {showProfile && (
              <motion.div
                className="dropdown profile-dropdown"
                initial={{ opacity: 0, y: 10, scale: 0.95 }}
                animate={{ opacity: 1, y: 0, scale: 1 }}
                exit={{ opacity: 0, y: 10, scale: 0.95 }}
                transition={{ duration: 0.2 }}
              >
                <div className="dropdown-item">
                  <User size={16} />
                  <span>Profile</span>
                </div>
                <div className="dropdown-item">
                  <Settings size={16} />
                  <span>Settings</span>
                </div>
                <div className="dropdown-item">
                  <HelpCircle size={16} />
                  <span>Help & Support</span>
                </div>
                <div className="dropdown-divider" />
                <div className="dropdown-item danger">
                  <LogOut size={16} />
                  <span>Sign out</span>
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      </div>

      <style>{`
        .header {
          height: var(--header-height);
          background: rgba(10, 10, 15, 0.8);
          backdrop-filter: blur(20px);
          border-bottom: 1px solid var(--color-border-primary);
          display: flex;
          align-items: center;
          justify-content: space-between;
          padding: 0 var(--space-6);
          position: sticky;
          top: 0;
          z-index: var(--z-sticky);
        }

        .header-left {
          flex: 1;
        }

        .page-title h1 {
          font-size: var(--text-xl);
          font-weight: var(--font-semibold);
          margin: 0;
        }

        .page-title p {
          font-size: var(--text-sm);
          color: var(--color-text-tertiary);
          margin: 0;
        }

        .header-center {
          flex: 2;
          max-width: 500px;
          padding: 0 var(--space-8);
        }

        .search-container {
          position: relative;
          width: 100%;
        }

        .search-icon {
          position: absolute;
          left: var(--space-4);
          top: 50%;
          transform: translateY(-50%);
          color: var(--color-text-muted);
        }

        .search-input {
          width: 100%;
          height: 40px;
          padding: 0 var(--space-10) 0 var(--space-10);
          background: var(--color-bg-tertiary);
          border: 1px solid var(--color-border-secondary);
          border-radius: var(--radius-lg);
          color: var(--color-text-primary);
          font-size: var(--text-sm);
          transition: all var(--transition-fast);
        }

        .search-input:focus {
          border-color: var(--color-accent-quantum);
          box-shadow: 0 0 0 3px rgba(124, 58, 237, 0.2);
        }

        .search-shortcut {
          position: absolute;
          right: var(--space-3);
          top: 50%;
          transform: translateY(-50%);
          padding: var(--space-1) var(--space-2);
          background: var(--color-bg-card);
          border: 1px solid var(--color-border-primary);
          border-radius: var(--radius-sm);
          font-size: var(--text-xs);
          color: var(--color-text-muted);
          font-family: inherit;
        }

        .header-right {
          flex: 1;
          display: flex;
          align-items: center;
          justify-content: flex-end;
          gap: var(--space-4);
        }

        .quantum-indicator {
          display: flex;
          align-items: center;
          gap: var(--space-2);
          padding: var(--space-2) var(--space-3);
          background: rgba(124, 58, 237, 0.1);
          border: 1px solid rgba(124, 58, 237, 0.3);
          border-radius: var(--radius-full);
          font-size: var(--text-xs);
          color: var(--color-accent-quantum-light);
        }

        .quantum-dot {
          width: 6px;
          height: 6px;
          background: var(--color-accent-quantum);
          border-radius: 50%;
          animation: quantumPulse 2s ease-in-out infinite;
        }

        .quantum-icon {
          animation: spin 4s linear infinite;
        }

        .icon-btn {
          position: relative;
          width: 40px;
          height: 40px;
          background: var(--color-bg-glass);
          border: 1px solid var(--color-border-primary);
          border-radius: var(--radius-lg);
          color: var(--color-text-secondary);
          cursor: pointer;
          display: flex;
          align-items: center;
          justify-content: center;
          transition: all var(--transition-fast);
        }

        .icon-btn:hover {
          background: var(--color-bg-card-hover);
          color: var(--color-text-primary);
          border-color: var(--color-accent-quantum);
        }

        .notification-badge {
          position: absolute;
          top: -4px;
          right: -4px;
          width: 18px;
          height: 18px;
          background: var(--color-accent-danger);
          border-radius: 50%;
          font-size: 10px;
          font-weight: var(--font-bold);
          display: flex;
          align-items: center;
          justify-content: center;
          color: white;
        }

        .notification-container,
        .profile-container {
          position: relative;
        }

        .dropdown {
          position: absolute;
          top: calc(100% + 8px);
          right: 0;
          background: var(--color-bg-secondary);
          border: 1px solid var(--color-border-primary);
          border-radius: var(--radius-xl);
          box-shadow: var(--shadow-xl);
          overflow: hidden;
          z-index: var(--z-dropdown);
        }

        .notifications-dropdown {
          width: 360px;
        }

        .dropdown-header {
          display: flex;
          align-items: center;
          justify-content: space-between;
          padding: var(--space-4);
          border-bottom: 1px solid var(--color-border-secondary);
        }

        .dropdown-header h4 {
          font-size: var(--text-sm);
          font-weight: var(--font-semibold);
          margin: 0;
        }

        .text-btn {
          background: none;
          border: none;
          color: var(--color-accent-quantum);
          font-size: var(--text-xs);
          cursor: pointer;
          transition: color var(--transition-fast);
        }

        .text-btn:hover {
          color: var(--color-accent-quantum-light);
        }

        .notifications-list {
          max-height: 300px;
          overflow-y: auto;
        }

        .notification-item {
          display: flex;
          align-items: flex-start;
          gap: var(--space-3);
          padding: var(--space-3) var(--space-4);
          border-bottom: 1px solid var(--color-border-secondary);
          transition: background var(--transition-fast);
          cursor: pointer;
        }

        .notification-item:hover {
          background: var(--color-bg-glass);
        }

        .notification-item:last-child {
          border-bottom: none;
        }

        .notification-dot {
          width: 8px;
          height: 8px;
          border-radius: 50%;
          margin-top: 6px;
          flex-shrink: 0;
        }

        .notification-item.alert .notification-dot { background: var(--color-accent-danger); }
        .notification-item.success .notification-dot { background: var(--color-accent-success); }
        .notification-item.info .notification-dot { background: var(--color-accent-cyan); }
        .notification-item.warning .notification-dot { background: var(--color-accent-warning); }

        .notification-content p {
          font-size: var(--text-sm);
          color: var(--color-text-primary);
          margin: 0 0 var(--space-1) 0;
        }

        .notification-content span {
          font-size: var(--text-xs);
          color: var(--color-text-muted);
        }

        .dropdown-footer {
          padding: var(--space-3) var(--space-4);
          border-top: 1px solid var(--color-border-secondary);
          text-align: center;
        }

        .profile-btn {
          display: flex;
          align-items: center;
          gap: var(--space-2);
          padding: var(--space-2) var(--space-3);
          background: var(--color-bg-glass);
          border: 1px solid var(--color-border-primary);
          border-radius: var(--radius-lg);
          color: var(--color-text-primary);
          cursor: pointer;
          transition: all var(--transition-fast);
        }

        .profile-btn:hover {
          background: var(--color-bg-card-hover);
          border-color: var(--color-accent-quantum);
        }

        .avatar {
          width: 32px;
          height: 32px;
          background: var(--gradient-quantum);
          border-radius: var(--radius-md);
          display: flex;
          align-items: center;
          justify-content: center;
          color: white;
        }

        .profile-name {
          font-size: var(--text-sm);
          font-weight: var(--font-medium);
        }

        .profile-dropdown {
          width: 200px;
          padding: var(--space-2);
        }

        .dropdown-item {
          display: flex;
          align-items: center;
          gap: var(--space-3);
          padding: var(--space-3);
          border-radius: var(--radius-md);
          color: var(--color-text-secondary);
          font-size: var(--text-sm);
          cursor: pointer;
          transition: all var(--transition-fast);
        }

        .dropdown-item:hover {
          background: var(--color-bg-glass);
          color: var(--color-text-primary);
        }

        .dropdown-item.danger {
          color: var(--color-accent-danger);
        }

        .dropdown-item.danger:hover {
          background: rgba(239, 68, 68, 0.1);
        }

        .dropdown-divider {
          height: 1px;
          background: var(--color-border-secondary);
          margin: var(--space-2) 0;
        }
      `}</style>
    </header>
  );
}
