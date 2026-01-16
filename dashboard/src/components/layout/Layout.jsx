import { useState } from 'react';
import { Outlet, useLocation } from 'react-router-dom';
import { motion } from 'framer-motion';
import Sidebar from './Sidebar';
import Header from './Header';

const pageTitles = {
  '/': { title: 'Dashboard', subtitle: 'Overview of fraud detection metrics and quantum optimization status' },
  '/claims': { title: 'Claims Scoring', subtitle: 'Analyze individual claims with ML-powered fraud probability scores' },
  '/providers': { title: 'Provider Risk', subtitle: 'Multi-dimensional risk assessment for healthcare providers' },
  '/audit': { title: 'Audit Optimization', subtitle: 'QUBO-based optimal audit selection with quantum solvers' },
  '/rings': { title: 'Ring Discovery', subtitle: 'Detect collusion networks using quantum community detection' },
  '/quantum': { title: 'Quantum Metrics', subtitle: 'Performance benchmarks comparing quantum vs classical solvers' },
  '/settings': { title: 'Settings', subtitle: 'Configure system preferences and API connections' }
};

export default function Layout() {
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const location = useLocation();

  const { title, subtitle } = pageTitles[location.pathname] || { title: 'PM-JAY QFM', subtitle: '' };

  return (
    <div className="app-layout">
      <Sidebar
        collapsed={sidebarCollapsed}
        onToggle={() => setSidebarCollapsed(!sidebarCollapsed)}
      />

      <motion.main
        className="main-content"
        initial={false}
        animate={{ marginLeft: sidebarCollapsed ? 72 : 260 }}
        transition={{ duration: 0.3, ease: 'easeInOut' }}
      >
        <Header title={title} subtitle={subtitle} />

        <div className="page-content">
          <motion.div
            key={location.pathname}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.3 }}
          >
            <Outlet />
          </motion.div>
        </div>
      </motion.main>

      <style>{`
        .app-layout {
          min-height: 100vh;
          background: var(--color-bg-primary);
        }

        .main-content {
          min-height: 100vh;
          display: flex;
          flex-direction: column;
        }

        .page-content {
          flex: 1;
          padding: var(--space-6);
          overflow-x: hidden;
        }

        @media (max-width: 768px) {
          .main-content {
            margin-left: 0 !important;
          }

          .page-content {
            padding: var(--space-4);
          }
        }
      `}</style>
    </div>
  );
}
