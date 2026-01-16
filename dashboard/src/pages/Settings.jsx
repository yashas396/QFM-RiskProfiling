import { useState } from 'react';
import { motion } from 'framer-motion';
import {
  Settings as SettingsIcon,
  Server,
  Database,
  Key,
  Bell,
  Shield,
  Atom,
  Save,
  RefreshCw,
  CheckCircle,
  AlertTriangle
} from 'lucide-react';
import Card from '../components/ui/Card';
import Button from '../components/ui/Button';
import Badge from '../components/ui/Badge';

export default function Settings() {
  const [settings, setSettings] = useState({
    apiEndpoint: 'http://localhost:8000',
    dwaveToken: '••••••••••••••••',
    notificationsEnabled: true,
    autoRefresh: true,
    refreshInterval: 30,
    quantumSolverDefault: true
  });

  const [connectionStatus, setConnectionStatus] = useState({
    api: 'connected',
    dwave: 'connected',
    database: 'connected'
  });

  const [saving, setSaving] = useState(false);

  const handleSave = async () => {
    setSaving(true);
    await new Promise(resolve => setTimeout(resolve, 1000));
    setSaving(false);
  };

  const testConnection = async (type) => {
    setConnectionStatus(prev => ({ ...prev, [type]: 'testing' }));
    await new Promise(resolve => setTimeout(resolve, 1500));
    setConnectionStatus(prev => ({ ...prev, [type]: 'connected' }));
  };

  return (
    <div className="settings-page">
      <div className="settings-grid">
        {/* API Configuration */}
        <Card className="settings-card">
          <div className="card-header">
            <div className="header-icon">
              <Server size={20} />
            </div>
            <div>
              <h3>API Configuration</h3>
              <p>FastAPI backend connection settings</p>
            </div>
          </div>

          <div className="settings-form">
            <div className="form-group">
              <label>API Endpoint</label>
              <div className="input-with-status">
                <input
                  type="text"
                  value={settings.apiEndpoint}
                  onChange={(e) => setSettings(prev => ({ ...prev, apiEndpoint: e.target.value }))}
                />
                <Badge
                  variant={connectionStatus.api === 'connected' ? 'success' : 'warning'}
                  dot
                  pulse={connectionStatus.api === 'testing'}
                >
                  {connectionStatus.api === 'connected' ? 'Connected' : 'Testing...'}
                </Badge>
              </div>
            </div>

            <Button
              variant="secondary"
              size="sm"
              icon={RefreshCw}
              onClick={() => testConnection('api')}
            >
              Test Connection
            </Button>
          </div>
        </Card>

        {/* D-Wave Configuration */}
        <Card className="settings-card">
          <div className="card-header">
            <div className="header-icon quantum">
              <Atom size={20} />
            </div>
            <div>
              <h3>Quantum Solver Configuration</h3>
              <p>D-Wave quantum annealer settings</p>
            </div>
          </div>

          <div className="settings-form">
            <div className="form-group">
              <label>D-Wave API Token</label>
              <div className="input-with-status">
                <input
                  type="password"
                  value={settings.dwaveToken}
                  onChange={(e) => setSettings(prev => ({ ...prev, dwaveToken: e.target.value }))}
                />
                <Badge
                  variant={connectionStatus.dwave === 'connected' ? 'success' : 'warning'}
                  dot
                  pulse={connectionStatus.dwave === 'testing'}
                >
                  {connectionStatus.dwave === 'connected' ? 'Authenticated' : 'Testing...'}
                </Badge>
              </div>
            </div>

            <div className="form-group">
              <label className="toggle-label">
                <span>Use quantum solver by default</span>
                <input
                  type="checkbox"
                  checked={settings.quantumSolverDefault}
                  onChange={(e) => setSettings(prev => ({ ...prev, quantumSolverDefault: e.target.checked }))}
                  className="toggle-input"
                />
                <span className="toggle-switch" />
              </label>
            </div>

            <Button
              variant="secondary"
              size="sm"
              icon={RefreshCw}
              onClick={() => testConnection('dwave')}
            >
              Test Connection
            </Button>
          </div>
        </Card>

        {/* Database Configuration */}
        <Card className="settings-card">
          <div className="card-header">
            <div className="header-icon cyan">
              <Database size={20} />
            </div>
            <div>
              <h3>Database Configuration</h3>
              <p>Data storage and caching settings</p>
            </div>
          </div>

          <div className="settings-form">
            <div className="status-row">
              <span>PostgreSQL</span>
              <Badge variant="success" dot>Connected</Badge>
            </div>
            <div className="status-row">
              <span>Redis Cache</span>
              <Badge variant="success" dot>Connected</Badge>
            </div>
            <div className="status-row">
              <span>Model Storage</span>
              <Badge variant="success" dot>Available</Badge>
            </div>
          </div>
        </Card>

        {/* Notification Settings */}
        <Card className="settings-card">
          <div className="card-header">
            <div className="header-icon warning">
              <Bell size={20} />
            </div>
            <div>
              <h3>Notifications</h3>
              <p>Alert and notification preferences</p>
            </div>
          </div>

          <div className="settings-form">
            <div className="form-group">
              <label className="toggle-label">
                <span>Enable notifications</span>
                <input
                  type="checkbox"
                  checked={settings.notificationsEnabled}
                  onChange={(e) => setSettings(prev => ({ ...prev, notificationsEnabled: e.target.checked }))}
                  className="toggle-input"
                />
                <span className="toggle-switch" />
              </label>
            </div>

            <div className="form-group">
              <label className="toggle-label">
                <span>Auto-refresh dashboard</span>
                <input
                  type="checkbox"
                  checked={settings.autoRefresh}
                  onChange={(e) => setSettings(prev => ({ ...prev, autoRefresh: e.target.checked }))}
                  className="toggle-input"
                />
                <span className="toggle-switch" />
              </label>
            </div>

            {settings.autoRefresh && (
              <div className="form-group">
                <label>Refresh interval (seconds)</label>
                <input
                  type="number"
                  value={settings.refreshInterval}
                  onChange={(e) => setSettings(prev => ({ ...prev, refreshInterval: parseInt(e.target.value) }))}
                  min={10}
                  max={300}
                />
              </div>
            )}
          </div>
        </Card>

        {/* Security Settings */}
        <Card className="settings-card full-width">
          <div className="card-header">
            <div className="header-icon danger">
              <Shield size={20} />
            </div>
            <div>
              <h3>Security Settings</h3>
              <p>Authentication and access control</p>
            </div>
          </div>

          <div className="security-grid">
            <div className="security-item">
              <CheckCircle size={18} className="success" />
              <div>
                <span className="security-label">HTTPS Enabled</span>
                <span className="security-desc">All API communications are encrypted</span>
              </div>
            </div>
            <div className="security-item">
              <CheckCircle size={18} className="success" />
              <div>
                <span className="security-label">JWT Authentication</span>
                <span className="security-desc">Token-based authentication active</span>
              </div>
            </div>
            <div className="security-item">
              <CheckCircle size={18} className="success" />
              <div>
                <span className="security-label">Audit Logging</span>
                <span className="security-desc">All actions are logged for compliance</span>
              </div>
            </div>
            <div className="security-item">
              <AlertTriangle size={18} className="warning" />
              <div>
                <span className="security-label">2FA</span>
                <span className="security-desc">Two-factor authentication not configured</span>
              </div>
            </div>
          </div>
        </Card>
      </div>

      {/* Save Button */}
      <div className="save-bar">
        <Button
          variant="primary"
          icon={Save}
          onClick={handleSave}
          loading={saving}
        >
          {saving ? 'Saving...' : 'Save Changes'}
        </Button>
      </div>

      <style>{`
        .settings-page {
          display: flex;
          flex-direction: column;
          gap: var(--space-6);
        }

        .settings-grid {
          display: grid;
          grid-template-columns: repeat(2, 1fr);
          gap: var(--space-6);
        }

        .settings-card {
          padding: var(--space-6);
        }

        .settings-card.full-width {
          grid-column: 1 / -1;
        }

        .card-header {
          display: flex;
          gap: var(--space-4);
          margin-bottom: var(--space-6);
        }

        .header-icon {
          width: 44px;
          height: 44px;
          background: rgba(124, 58, 237, 0.1);
          border-radius: var(--radius-lg);
          display: flex;
          align-items: center;
          justify-content: center;
          color: var(--color-accent-quantum);
          flex-shrink: 0;
        }

        .header-icon.quantum {
          background: rgba(124, 58, 237, 0.1);
          color: var(--color-accent-quantum);
        }

        .header-icon.cyan {
          background: rgba(6, 182, 212, 0.1);
          color: var(--color-accent-cyan);
        }

        .header-icon.warning {
          background: rgba(245, 158, 11, 0.1);
          color: var(--color-accent-warning);
        }

        .header-icon.danger {
          background: rgba(239, 68, 68, 0.1);
          color: var(--color-accent-danger);
        }

        .card-header h3 {
          font-size: var(--text-lg);
          margin-bottom: var(--space-1);
        }

        .card-header p {
          font-size: var(--text-sm);
          color: var(--color-text-muted);
          margin: 0;
        }

        .settings-form {
          display: flex;
          flex-direction: column;
          gap: var(--space-4);
        }

        .form-group {
          display: flex;
          flex-direction: column;
          gap: var(--space-2);
        }

        .form-group > label {
          font-size: var(--text-sm);
          font-weight: var(--font-medium);
          color: var(--color-text-secondary);
        }

        .form-group input[type="text"],
        .form-group input[type="password"],
        .form-group input[type="number"] {
          width: 100%;
          padding: var(--space-3) var(--space-4);
          background: var(--color-bg-tertiary);
          border: 1px solid var(--color-border-primary);
          border-radius: var(--radius-md);
          color: var(--color-text-primary);
          font-size: var(--text-sm);
        }

        .form-group input:focus {
          outline: none;
          border-color: var(--color-accent-quantum);
          box-shadow: 0 0 0 3px rgba(124, 58, 237, 0.2);
        }

        .input-with-status {
          display: flex;
          gap: var(--space-3);
          align-items: center;
        }

        .input-with-status input {
          flex: 1;
        }

        .toggle-label {
          display: flex;
          align-items: center;
          justify-content: space-between;
          cursor: pointer;
          font-size: var(--text-sm);
          color: var(--color-text-secondary);
        }

        .toggle-input {
          display: none;
        }

        .toggle-switch {
          width: 44px;
          height: 24px;
          background: var(--color-bg-tertiary);
          border-radius: var(--radius-full);
          position: relative;
          transition: all var(--transition-fast);
        }

        .toggle-switch::after {
          content: '';
          position: absolute;
          top: 2px;
          left: 2px;
          width: 20px;
          height: 20px;
          background: var(--color-text-muted);
          border-radius: 50%;
          transition: all var(--transition-fast);
        }

        .toggle-input:checked + .toggle-switch {
          background: var(--color-accent-quantum);
        }

        .toggle-input:checked + .toggle-switch::after {
          left: calc(100% - 22px);
          background: white;
        }

        .status-row {
          display: flex;
          justify-content: space-between;
          align-items: center;
          padding: var(--space-3);
          background: var(--color-bg-glass);
          border-radius: var(--radius-md);
          font-size: var(--text-sm);
        }

        .security-grid {
          display: grid;
          grid-template-columns: repeat(2, 1fr);
          gap: var(--space-4);
        }

        .security-item {
          display: flex;
          gap: var(--space-3);
          padding: var(--space-4);
          background: var(--color-bg-glass);
          border-radius: var(--radius-lg);
        }

        .security-item svg.success {
          color: var(--color-accent-success);
        }

        .security-item svg.warning {
          color: var(--color-accent-warning);
        }

        .security-label {
          display: block;
          font-weight: var(--font-medium);
          margin-bottom: var(--space-1);
        }

        .security-desc {
          display: block;
          font-size: var(--text-sm);
          color: var(--color-text-muted);
        }

        .save-bar {
          display: flex;
          justify-content: flex-end;
          padding: var(--space-4);
          background: var(--color-bg-card);
          border: 1px solid var(--color-border-primary);
          border-radius: var(--radius-xl);
        }

        @media (max-width: 1024px) {
          .settings-grid {
            grid-template-columns: 1fr;
          }

          .security-grid {
            grid-template-columns: 1fr;
          }
        }
      `}</style>
    </div>
  );
}
