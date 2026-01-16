import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Layout from './components/layout/Layout';
import Dashboard from './pages/Dashboard';
import ClaimsScoring from './pages/ClaimsScoring';
import ProviderRisk from './pages/ProviderRisk';
import AuditOptimization from './pages/AuditOptimization';
import RingDiscovery from './pages/RingDiscovery';
import QuantumMetrics from './pages/QuantumMetrics';
import Settings from './pages/Settings';

export default function App() {
  return (
    <Router>
      <Routes>
        <Route path="/" element={<Layout />}>
          <Route index element={<Dashboard />} />
          <Route path="claims" element={<ClaimsScoring />} />
          <Route path="providers" element={<ProviderRisk />} />
          <Route path="audit" element={<AuditOptimization />} />
          <Route path="rings" element={<RingDiscovery />} />
          <Route path="quantum" element={<QuantumMetrics />} />
          <Route path="settings" element={<Settings />} />
        </Route>
      </Routes>
    </Router>
  );
}
