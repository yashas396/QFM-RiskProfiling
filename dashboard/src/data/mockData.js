// Mock data for demo mode when FastAPI backend is not running

export const mockData = {
  // Dashboard Statistics
  dashboardStats: {
    kpis: {
      claimsProcessed: { value: 48572, trend: 'up', trendValue: '+12.5%' },
      fraudDetected: { value: 847, trend: 'up', trendValue: '+8.3%' },
      recoveryAmount: { value: 23450000, trend: 'up', trendValue: '+15.2%' },
      auditHitRate: { value: 73.2, trend: 'up', trendValue: '+5.1%' }
    },
    riskDistribution: [
      { name: 'Critical', value: 127, color: '#ef4444' },
      { name: 'High', value: 342, color: '#f59e0b' },
      { name: 'Medium', value: 1256, color: '#06b6d4' },
      { name: 'Low', value: 46847, color: '#10b981' }
    ],
    trendData: [
      { name: 'Jan', claims: 4200, fraud: 63, recovered: 1800000 },
      { name: 'Feb', claims: 4800, fraud: 72, recovered: 2100000 },
      { name: 'Mar', claims: 5100, fraud: 85, recovered: 2400000 },
      { name: 'Apr', claims: 4900, fraud: 78, recovered: 2200000 },
      { name: 'May', claims: 5400, fraud: 92, recovered: 2800000 },
      { name: 'Jun', claims: 5800, fraud: 98, recovered: 3100000 },
      { name: 'Jul', claims: 6200, fraud: 105, recovered: 3400000 },
      { name: 'Aug', claims: 5900, fraud: 89, recovered: 2900000 },
      { name: 'Sep', claims: 6500, fraud: 112, recovered: 3800000 },
      { name: 'Oct', claims: 6800, fraud: 118, recovered: 4200000 },
      { name: 'Nov', claims: 7200, fraud: 125, recovered: 4600000 },
      { name: 'Dec', claims: 7572, fraud: 132, recovered: 5100000 }
    ],
    recentAlerts: [
      { id: 1, type: 'critical', message: 'Potential fraud ring detected involving 5 providers', time: '5m ago', provider: 'PRV-1234' },
      { id: 2, type: 'high', message: 'Unusual claim pattern from Provider PRV-5678', time: '12m ago', provider: 'PRV-5678' },
      { id: 3, type: 'high', message: 'High-value claim CLM-98765 flagged for review', time: '23m ago', claim: 'CLM-98765' },
      { id: 4, type: 'medium', message: 'Provider PRV-9012 exceeded daily claim threshold', time: '45m ago', provider: 'PRV-9012' },
      { id: 5, type: 'medium', message: 'Geographic anomaly detected in claim submission', time: '1h ago', claim: 'CLM-54321' }
    ]
  },

  // Claims data
  claims: [
    { id: 'CLM-78456', beneficiary: 'PMJAY-KA-12345', provider: 'PRV-1234', procedure: 'Cardiac Surgery', amount: 250000, fraud_probability: 0.92, risk_tier: 'Critical', date: '2024-12-15', status: 'Flagged' },
    { id: 'CLM-78457', beneficiary: 'PMJAY-MH-67890', provider: 'PRV-5678', procedure: 'Knee Replacement', amount: 180000, fraud_probability: 0.78, risk_tier: 'High', date: '2024-12-14', status: 'Under Review' },
    { id: 'CLM-78458', beneficiary: 'PMJAY-TN-11223', provider: 'PRV-9012', procedure: 'Appendectomy', amount: 45000, fraud_probability: 0.65, risk_tier: 'High', date: '2024-12-14', status: 'Under Review' },
    { id: 'CLM-78459', beneficiary: 'PMJAY-UP-33445', provider: 'PRV-3456', procedure: 'Cataract Surgery', amount: 35000, fraud_probability: 0.45, risk_tier: 'Medium', date: '2024-12-13', status: 'Pending' },
    { id: 'CLM-78460', beneficiary: 'PMJAY-GJ-55667', provider: 'PRV-7890', procedure: 'Dialysis', amount: 28000, fraud_probability: 0.38, risk_tier: 'Medium', date: '2024-12-13', status: 'Pending' },
    { id: 'CLM-78461', beneficiary: 'PMJAY-RJ-77889', provider: 'PRV-2345', procedure: 'Hernia Repair', amount: 52000, fraud_probability: 0.22, risk_tier: 'Low', date: '2024-12-12', status: 'Approved' },
    { id: 'CLM-78462', beneficiary: 'PMJAY-MP-99001', provider: 'PRV-6789', procedure: 'Cholecystectomy', amount: 65000, fraud_probability: 0.15, risk_tier: 'Low', date: '2024-12-12', status: 'Approved' },
    { id: 'CLM-78463', beneficiary: 'PMJAY-WB-22334', provider: 'PRV-0123', procedure: 'Hysterectomy', amount: 85000, fraud_probability: 0.12, risk_tier: 'Low', date: '2024-12-11', status: 'Approved' },
    { id: 'CLM-78464', beneficiary: 'PMJAY-KL-44556', provider: 'PRV-4567', procedure: 'Spinal Surgery', amount: 320000, fraud_probability: 0.88, risk_tier: 'Critical', date: '2024-12-11', status: 'Flagged' },
    { id: 'CLM-78465', beneficiary: 'PMJAY-AP-66778', provider: 'PRV-8901', procedure: 'Hip Replacement', amount: 195000, fraud_probability: 0.72, risk_tier: 'High', date: '2024-12-10', status: 'Under Review' }
  ],

  // Provider data
  providers: [
    { id: 'PRV-1234', name: 'City Heart Hospital', location: 'Bengaluru, KA', specialty: 'Cardiology', composite_score: 0.89, components: { volume: 0.92, amount: 0.85, pattern: 0.88, network: 0.91 }, claims_count: 234, total_amount: 58500000, anomaly_flags: ['High claim volume', 'Network connections'] },
    { id: 'PRV-5678', name: 'Metro Orthopedic Center', location: 'Mumbai, MH', specialty: 'Orthopedics', composite_score: 0.76, components: { volume: 0.72, amount: 0.81, pattern: 0.78, network: 0.73 }, claims_count: 189, total_amount: 42300000, anomaly_flags: ['Unusual procedure mix'] },
    { id: 'PRV-9012', name: 'Sunrise Medical College', location: 'Chennai, TN', specialty: 'Multi-specialty', composite_score: 0.68, components: { volume: 0.65, amount: 0.72, pattern: 0.68, network: 0.67 }, claims_count: 312, total_amount: 34200000, anomaly_flags: ['Weekend claim patterns'] },
    { id: 'PRV-3456', name: 'Vision Eye Care', location: 'Lucknow, UP', specialty: 'Ophthalmology', composite_score: 0.45, components: { volume: 0.42, amount: 0.48, pattern: 0.45, network: 0.45 }, claims_count: 156, total_amount: 12800000, anomaly_flags: [] },
    { id: 'PRV-7890', name: 'Kidney Care Dialysis', location: 'Ahmedabad, GJ', specialty: 'Nephrology', composite_score: 0.38, components: { volume: 0.35, amount: 0.42, pattern: 0.38, network: 0.37 }, claims_count: 423, total_amount: 18900000, anomaly_flags: [] },
    { id: 'PRV-2345', name: 'General Surgery Hospital', location: 'Jaipur, RJ', specialty: 'General Surgery', composite_score: 0.25, components: { volume: 0.22, amount: 0.28, pattern: 0.25, network: 0.25 }, claims_count: 198, total_amount: 15600000, anomaly_flags: [] },
    { id: 'PRV-6789', name: 'Wellness Multi Hospital', location: 'Bhopal, MP', specialty: 'Multi-specialty', composite_score: 0.18, components: { volume: 0.15, amount: 0.21, pattern: 0.18, network: 0.18 }, claims_count: 267, total_amount: 21400000, anomaly_flags: [] },
    { id: 'PRV-0123', name: 'Women Health Center', location: 'Kolkata, WB', specialty: 'Gynecology', composite_score: 0.12, components: { volume: 0.10, amount: 0.14, pattern: 0.12, network: 0.12 }, claims_count: 145, total_amount: 9800000, anomaly_flags: [] }
  ],

  // Audit optimization results
  auditResults: {
    solver_type: 'quantum',
    computation_time: 2.34,
    selected_providers: ['PRV-1234', 'PRV-5678', 'PRV-9012', 'PRV-3456', 'PRV-7890'],
    total_expected_recovery: 15200000,
    optimization_metrics: {
      objective_value: 0.847,
      constraint_satisfaction: 0.98,
      budget_utilization: 0.92
    },
    provider_details: [
      { id: 'PRV-1234', name: 'City Heart Hospital', risk_score: 0.89, expected_recovery: 5200000, audit_cost: 450000 },
      { id: 'PRV-5678', name: 'Metro Orthopedic Center', risk_score: 0.76, expected_recovery: 3800000, audit_cost: 380000 },
      { id: 'PRV-9012', name: 'Sunrise Medical College', risk_score: 0.68, expected_recovery: 2900000, audit_cost: 320000 },
      { id: 'PRV-3456', name: 'Vision Eye Care', risk_score: 0.45, expected_recovery: 1800000, audit_cost: 250000 },
      { id: 'PRV-7890', name: 'Kidney Care Dialysis', risk_score: 0.38, expected_recovery: 1500000, audit_cost: 220000 }
    ],
    comparison: {
      quantum: { time: 2.34, quality: 0.847 },
      classical: { time: 45.67, quality: 0.812 }
    }
  },

  // Ring discovery results
  ringDiscovery: {
    communities_found: 3,
    total_nodes: 15,
    total_edges: 28,
    modularity_score: 0.72,
    nodes: [
      { id: 'PRV-1234', label: 'City Heart', community: 0, risk: 0.89 },
      { id: 'PRV-5678', label: 'Metro Ortho', community: 0, risk: 0.76 },
      { id: 'PRV-9012', label: 'Sunrise Med', community: 0, risk: 0.68 },
      { id: 'BEN-1001', label: 'Patient A', community: 0, risk: 0.45 },
      { id: 'BEN-1002', label: 'Patient B', community: 0, risk: 0.52 },
      { id: 'PRV-3456', label: 'Vision Eye', community: 1, risk: 0.45 },
      { id: 'PRV-7890', label: 'Kidney Care', community: 1, risk: 0.38 },
      { id: 'BEN-2001', label: 'Patient C', community: 1, risk: 0.35 },
      { id: 'BEN-2002', label: 'Patient D', community: 1, risk: 0.28 },
      { id: 'BEN-2003', label: 'Patient E', community: 1, risk: 0.32 },
      { id: 'PRV-2345', label: 'Gen Surgery', community: 2, risk: 0.25 },
      { id: 'PRV-6789', label: 'Wellness', community: 2, risk: 0.18 },
      { id: 'PRV-0123', label: 'Women Health', community: 2, risk: 0.12 },
      { id: 'BEN-3001', label: 'Patient F', community: 2, risk: 0.15 },
      { id: 'BEN-3002', label: 'Patient G', community: 2, risk: 0.18 }
    ],
    links: [
      { source: 'PRV-1234', target: 'PRV-5678', weight: 0.85 },
      { source: 'PRV-1234', target: 'PRV-9012', weight: 0.72 },
      { source: 'PRV-5678', target: 'PRV-9012', weight: 0.68 },
      { source: 'PRV-1234', target: 'BEN-1001', weight: 0.45 },
      { source: 'PRV-1234', target: 'BEN-1002', weight: 0.52 },
      { source: 'PRV-5678', target: 'BEN-1001', weight: 0.38 },
      { source: 'PRV-5678', target: 'BEN-1002', weight: 0.42 },
      { source: 'PRV-9012', target: 'BEN-1001', weight: 0.35 },
      { source: 'PRV-3456', target: 'PRV-7890', weight: 0.55 },
      { source: 'PRV-3456', target: 'BEN-2001', weight: 0.32 },
      { source: 'PRV-3456', target: 'BEN-2002', weight: 0.28 },
      { source: 'PRV-7890', target: 'BEN-2001', weight: 0.35 },
      { source: 'PRV-7890', target: 'BEN-2002', weight: 0.30 },
      { source: 'PRV-7890', target: 'BEN-2003', weight: 0.25 },
      { source: 'BEN-2001', target: 'BEN-2002', weight: 0.42 },
      { source: 'PRV-2345', target: 'PRV-6789', weight: 0.35 },
      { source: 'PRV-2345', target: 'PRV-0123', weight: 0.28 },
      { source: 'PRV-6789', target: 'PRV-0123', weight: 0.32 },
      { source: 'PRV-2345', target: 'BEN-3001', weight: 0.22 },
      { source: 'PRV-6789', target: 'BEN-3001', weight: 0.18 },
      { source: 'PRV-0123', target: 'BEN-3002', weight: 0.15 }
    ],
    communities: [
      { id: 0, name: 'High-Risk Network', member_count: 5, total_risk: 3.30, evidence: ['Shared patients', 'Claim timing correlation', 'Referral patterns'] },
      { id: 1, name: 'Medium-Risk Cluster', member_count: 5, total_risk: 1.78, evidence: ['Geographic proximity', 'Similar claim patterns'] },
      { id: 2, name: 'Low-Risk Group', member_count: 5, total_risk: 0.88, evidence: ['Normal referral pattern'] }
    ]
  },

  // Benchmark data
  benchmarks: {
    problem_sizes: [10, 20, 50, 100, 200, 500],
    quantum_times: [0.5, 0.8, 1.2, 2.1, 3.8, 8.5],
    classical_times: [0.2, 1.5, 12.0, 45.0, 180.0, 850.0],
    quantum_quality: [0.95, 0.94, 0.92, 0.89, 0.85, 0.78],
    classical_quality: [0.98, 0.96, 0.91, 0.85, 0.78, 0.65],
    comparison_chart: [
      { size: 10, quantum: 0.5, classical: 0.2, quantumQuality: 0.95, classicalQuality: 0.98 },
      { size: 20, quantum: 0.8, classical: 1.5, quantumQuality: 0.94, classicalQuality: 0.96 },
      { size: 50, quantum: 1.2, classical: 12.0, quantumQuality: 0.92, classicalQuality: 0.91 },
      { size: 100, quantum: 2.1, classical: 45.0, quantumQuality: 0.89, classicalQuality: 0.85 },
      { size: 200, quantum: 3.8, classical: 180.0, quantumQuality: 0.85, classicalQuality: 0.78 },
      { size: 500, quantum: 8.5, classical: 850.0, quantumQuality: 0.78, classicalQuality: 0.65 }
    ],
    summary: {
      avg_speedup: 47.3,
      quality_advantage: '+8.2%',
      optimal_problem_range: '50-200 providers',
      dwave_connectivity: 'Active',
      last_benchmark: '2024-12-15T10:30:00Z'
    }
  }
};

// Helper functions for generating dynamic mock data
export const generateRandomClaim = () => {
  const procedures = ['Cardiac Surgery', 'Knee Replacement', 'Cataract Surgery', 'Dialysis', 'Appendectomy', 'Hysterectomy', 'Spinal Surgery'];
  const states = ['KA', 'MH', 'TN', 'UP', 'GJ', 'RJ', 'MP', 'WB', 'KL', 'AP'];
  const probability = Math.random();

  return {
    id: `CLM-${Math.floor(Math.random() * 90000) + 10000}`,
    beneficiary: `PMJAY-${states[Math.floor(Math.random() * states.length)]}-${Math.floor(Math.random() * 90000) + 10000}`,
    provider: `PRV-${Math.floor(Math.random() * 9000) + 1000}`,
    procedure: procedures[Math.floor(Math.random() * procedures.length)],
    amount: Math.floor(Math.random() * 300000) + 20000,
    fraud_probability: probability,
    risk_tier: probability > 0.8 ? 'Critical' : probability > 0.6 ? 'High' : probability > 0.4 ? 'Medium' : 'Low',
    date: new Date(Date.now() - Math.floor(Math.random() * 30) * 24 * 60 * 60 * 1000).toISOString().split('T')[0],
    status: probability > 0.7 ? 'Flagged' : probability > 0.5 ? 'Under Review' : probability > 0.3 ? 'Pending' : 'Approved'
  };
};

export const formatCurrency = (value) => {
  if (value >= 10000000) {
    return `₹${(value / 10000000).toFixed(2)} Cr`;
  } else if (value >= 100000) {
    return `₹${(value / 100000).toFixed(2)} L`;
  }
  return `₹${value.toLocaleString()}`;
};

export const formatNumber = (value) => {
  if (value >= 1000000) {
    return `${(value / 1000000).toFixed(1)}M`;
  } else if (value >= 1000) {
    return `${(value / 1000).toFixed(1)}K`;
  }
  return value.toString();
};
