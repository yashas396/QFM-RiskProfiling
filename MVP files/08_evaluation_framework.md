# 08. Evaluation Framework

## Metrics, Benchmarks, and Success Criteria

---

## 8.1 Overview

This framework defines how we measure success across four dimensions (as specified in the PRD):
1. **Model Metrics** - Fraud prediction performance
2. **Operational Metrics** - System effectiveness
3. **Business Metrics** - Financial impact
4. **Quantum Module Metrics** - Optimization performance

---

## 8.2 Model Metrics (Fraud Prediction)

### 8.2.1 Primary Metrics

| Metric | Target | Formula | Rationale |
|--------|--------|---------|-----------|
| **PR-AUC** | > 0.35 | Area under Precision-Recall curve | Key metric for rare-event detection (fraud is ~1-5% of claims) |
| **Recall @ 30% Precision** | > 60% | Recall when precision = 0.30 | Catch most fraud without overwhelming reviewers |
| **Brier Score** | < 0.15 | Mean squared error of probabilities | Calibration quality for risk ranking |

### 8.2.2 Secondary Metrics

| Metric | Target | Description |
|--------|--------|-------------|
| **ROC-AUC** | > 0.85 | Overall discrimination |
| **F1 @ Optimal Threshold** | > 0.40 | Balanced precision-recall |
| **Calibration Error** | < 0.05 | Reliability diagram deviation |
| **Lift @ 10%** | > 5x | Top 10% captures 5x more fraud than random |

### 8.2.3 Evaluation Code

```python
from sklearn.metrics import (
    precision_recall_curve,
    average_precision_score,
    roc_auc_score,
    brier_score_loss,
    f1_score
)
import numpy as np

class ModelEvaluator:
    """
    Comprehensive model evaluation for fraud detection.
    """
    
    def __init__(self, y_true, y_pred_proba):
        self.y_true = np.array(y_true)
        self.y_pred_proba = np.array(y_pred_proba)
        
    def compute_all_metrics(self) -> dict:
        """Compute all evaluation metrics."""
        return {
            # Primary metrics
            "pr_auc": self.compute_pr_auc(),
            "recall_at_precision_30": self.compute_recall_at_precision(0.30),
            "brier_score": self.compute_brier_score(),
            
            # Secondary metrics
            "roc_auc": self.compute_roc_auc(),
            "f1_optimal": self.compute_optimal_f1(),
            "calibration_error": self.compute_calibration_error(),
            "lift_at_10pct": self.compute_lift(0.10),
            
            # Distribution stats
            "positive_rate": self.y_true.mean(),
            "prediction_mean": self.y_pred_proba.mean(),
        }
    
    def compute_pr_auc(self) -> float:
        """Precision-Recall AUC."""
        return average_precision_score(self.y_true, self.y_pred_proba)
    
    def compute_recall_at_precision(self, target_precision: float) -> float:
        """Recall when precision equals target."""
        precision, recall, thresholds = precision_recall_curve(
            self.y_true, self.y_pred_proba
        )
        
        # Find threshold where precision >= target
        valid_idx = precision >= target_precision
        if not valid_idx.any():
            return 0.0
        
        return recall[valid_idx].max()
    
    def compute_brier_score(self) -> float:
        """Brier score (lower is better)."""
        return brier_score_loss(self.y_true, self.y_pred_proba)
    
    def compute_roc_auc(self) -> float:
        """ROC AUC."""
        return roc_auc_score(self.y_true, self.y_pred_proba)
    
    def compute_optimal_f1(self) -> tuple:
        """F1 score at optimal threshold."""
        precision, recall, thresholds = precision_recall_curve(
            self.y_true, self.y_pred_proba
        )
        
        f1_scores = 2 * (precision * recall) / (precision + recall + 1e-10)
        optimal_idx = np.argmax(f1_scores)
        
        return {
            "f1": f1_scores[optimal_idx],
            "threshold": thresholds[optimal_idx] if optimal_idx < len(thresholds) else 0.5,
            "precision": precision[optimal_idx],
            "recall": recall[optimal_idx]
        }
    
    def compute_calibration_error(self, n_bins: int = 10) -> float:
        """Expected Calibration Error."""
        bin_boundaries = np.linspace(0, 1, n_bins + 1)
        ece = 0.0
        
        for i in range(n_bins):
            mask = (self.y_pred_proba >= bin_boundaries[i]) & \
                   (self.y_pred_proba < bin_boundaries[i + 1])
            
            if mask.sum() > 0:
                bin_confidence = self.y_pred_proba[mask].mean()
                bin_accuracy = self.y_true[mask].mean()
                bin_weight = mask.sum() / len(self.y_true)
                ece += bin_weight * abs(bin_accuracy - bin_confidence)
        
        return ece
    
    def compute_lift(self, percentile: float) -> float:
        """Lift at given percentile."""
        threshold_idx = int(len(self.y_pred_proba) * (1 - percentile))
        threshold = np.sort(self.y_pred_proba)[threshold_idx]
        
        top_pct_mask = self.y_pred_proba >= threshold
        top_pct_fraud_rate = self.y_true[top_pct_mask].mean()
        overall_fraud_rate = self.y_true.mean()
        
        return top_pct_fraud_rate / overall_fraud_rate if overall_fraud_rate > 0 else 0
    
    def generate_report(self) -> str:
        """Generate human-readable evaluation report."""
        metrics = self.compute_all_metrics()
        
        report = f"""
        ═══════════════════════════════════════════════════════════════
        MODEL EVALUATION REPORT
        ═══════════════════════════════════════════════════════════════
        
        PRIMARY METRICS (PRD Targets)
        ─────────────────────────────
        PR-AUC:                    {metrics['pr_auc']:.4f}  (Target: > 0.35) {'✓' if metrics['pr_auc'] > 0.35 else '✗'}
        Recall @ 30% Precision:    {metrics['recall_at_precision_30']:.4f}  (Target: > 0.60) {'✓' if metrics['recall_at_precision_30'] > 0.60 else '✗'}
        Brier Score:               {metrics['brier_score']:.4f}  (Target: < 0.15) {'✓' if metrics['brier_score'] < 0.15 else '✗'}
        
        SECONDARY METRICS
        ─────────────────
        ROC-AUC:                   {metrics['roc_auc']:.4f}
        F1 @ Optimal:              {metrics['f1_optimal']['f1']:.4f} (threshold={metrics['f1_optimal']['threshold']:.2f})
        Calibration Error:         {metrics['calibration_error']:.4f}
        Lift @ 10%:                {metrics['lift_at_10pct']:.2f}x
        
        DATASET STATS
        ─────────────
        Positive Rate:             {metrics['positive_rate']:.4f}
        Prediction Mean:           {metrics['prediction_mean']:.4f}
        ═══════════════════════════════════════════════════════════════
        """
        return report
```

---

## 8.3 Operational Metrics

### 8.3.1 Targets (from PRD)

| Metric | Target | Measurement Method |
|--------|--------|-------------------|
| **Audit Hit-Rate** | > 40% | Fraud found per audit / Total audits |
| **Investigator Productivity** | > 2x baseline | Cases processed per day vs historical |
| **Review Queue Time** | < 4 hours | Average time from flag to decision |

### 8.3.2 Tracking Implementation

```python
class OperationalMetricsTracker:
    """
    Track operational metrics over time.
    """
    
    def compute_audit_hit_rate(
        self,
        audit_results_df: pd.DataFrame,
        time_period: str = "30d"
    ) -> dict:
        """
        Compute audit hit rate for a time period.
        """
        # Filter by time period
        end_date = datetime.now()
        start_date = end_date - pd.Timedelta(time_period)
        
        period_audits = audit_results_df[
            (audit_results_df['audit_end_date'] >= start_date) &
            (audit_results_df['audit_end_date'] <= end_date)
        ]
        
        if len(period_audits) == 0:
            return {"hit_rate": None, "audits_completed": 0}
        
        # Compute hit rate
        fraud_found = period_audits['outcome'].isin(
            ['FRAUD_CONFIRMED', 'PARTIAL_FRAUD']
        ).sum()
        
        hit_rate = fraud_found / len(period_audits)
        
        return {
            "hit_rate": hit_rate,
            "audits_completed": len(period_audits),
            "fraud_found": fraud_found,
            "total_recovery": period_audits['recovery_amount'].sum(),
            "meets_target": hit_rate > 0.40
        }
    
    def compute_investigator_productivity(
        self,
        investigator_logs_df: pd.DataFrame,
        baseline_cases_per_day: float = 3.5
    ) -> dict:
        """
        Compare current productivity to baseline.
        """
        # Group by investigator and day
        daily_cases = investigator_logs_df.groupby(
            [investigator_logs_df['investigator_id'],
             investigator_logs_df['completed_at'].dt.date]
        ).size().reset_index(name='cases')
        
        avg_cases_per_day = daily_cases['cases'].mean()
        productivity_ratio = avg_cases_per_day / baseline_cases_per_day
        
        return {
            "avg_cases_per_day": avg_cases_per_day,
            "baseline": baseline_cases_per_day,
            "productivity_ratio": productivity_ratio,
            "meets_target": productivity_ratio > 2.0
        }
    
    def compute_review_queue_time(
        self,
        review_logs_df: pd.DataFrame
    ) -> dict:
        """
        Compute average time from flag to decision.
        """
        # Calculate time delta
        review_logs_df['time_to_decision'] = (
            review_logs_df['decision_timestamp'] - 
            review_logs_df['flagged_timestamp']
        )
        
        avg_time = review_logs_df['time_to_decision'].mean()
        avg_hours = avg_time.total_seconds() / 3600
        
        return {
            "avg_time_hours": avg_hours,
            "median_time_hours": review_logs_df['time_to_decision'].median().total_seconds() / 3600,
            "p95_time_hours": review_logs_df['time_to_decision'].quantile(0.95).total_seconds() / 3600,
            "meets_target": avg_hours < 4.0
        }
```

---

## 8.4 Business Metrics

### 8.4.1 Targets (from PRD)

| Metric | Target | Measurement |
|--------|--------|-------------|
| **Leakage Reduction** | > 20% | Year-over-year fraud recovery improvement |
| **False Positive Reduction** | Meaningful decrease | Legitimate claims delayed/denied |
| **Provider Friction** | Monitor | Complaints, appeal rates |

### 8.4.2 ROI Calculation

```python
def calculate_system_roi(
    period_metrics: dict,
    system_costs: dict
) -> dict:
    """
    Calculate ROI of the risk profiling system.
    """
    # Revenue/Savings
    fraud_recovered = period_metrics['total_fraud_recovered']
    fraud_prevented = period_metrics['estimated_fraud_prevented']
    
    total_value = fraud_recovered + fraud_prevented
    
    # Costs
    total_costs = (
        system_costs['infrastructure'] +
        system_costs['quantum_api'] +
        system_costs['personnel'] +
        system_costs['audit_costs']
    )
    
    # ROI
    net_value = total_value - total_costs
    roi = (net_value / total_costs) * 100 if total_costs > 0 else 0
    
    return {
        "total_value_₹": total_value,
        "total_costs_₹": total_costs,
        "net_value_₹": net_value,
        "roi_percentage": roi,
        "cost_per_fraud_detected": total_costs / period_metrics['fraud_cases_detected'],
        "recovery_per_₹_spent": fraud_recovered / total_costs
    }
```

---

## 8.5 Quantum Module Metrics

### 8.5.1 Targets (from PRD)

| Metric | Target | Description |
|--------|--------|-------------|
| **Objective Value vs Classical** | < 5% gap | QUBO solution vs Gurobi/OR-Tools |
| **Time-to-Solution** | < 60 seconds | For N=1000 entities |
| **Stability** | < 2% std dev | Across 20 runs |

### 8.5.2 Benchmarking Framework

```python
class QuantumBenchmark:
    """
    Benchmark QUBO solvers against classical alternatives.
    """
    
    def __init__(self, problem_instance):
        self.problem = problem_instance
        self.results = {}
        
    def run_full_benchmark(self, num_runs: int = 20) -> dict:
        """
        Run complete benchmark suite.
        """
        # D-Wave Hybrid
        self.results['dwave'] = self._benchmark_solver(
            self._solve_dwave,
            num_runs=num_runs
        )
        
        # Gurobi (Classical MILP)
        self.results['gurobi'] = self._benchmark_solver(
            self._solve_gurobi,
            num_runs=5  # Deterministic, fewer runs needed
        )
        
        # OR-Tools (Classical)
        self.results['ortools'] = self._benchmark_solver(
            self._solve_ortools,
            num_runs=5
        )
        
        # Simulated Annealing (Classical baseline)
        self.results['sa'] = self._benchmark_solver(
            self._solve_simulated_annealing,
            num_runs=num_runs
        )
        
        # Compute comparisons
        self._compute_comparisons()
        
        return self.results
    
    def _benchmark_solver(
        self,
        solver_func,
        num_runs: int
    ) -> dict:
        """
        Benchmark a single solver.
        """
        objectives = []
        times = []
        feasibility = []
        
        for _ in range(num_runs):
            start = time.time()
            result = solver_func(self.problem)
            elapsed = time.time() - start
            
            objectives.append(result['objective'])
            times.append(elapsed)
            feasibility.append(result['is_feasible'])
        
        return {
            "objective_mean": np.mean(objectives),
            "objective_std": np.std(objectives),
            "objective_best": np.max(objectives),
            "time_mean": np.mean(times),
            "time_std": np.std(times),
            "feasibility_rate": np.mean(feasibility),
            "num_runs": num_runs
        }
    
    def _compute_comparisons(self):
        """
        Compute comparison metrics.
        """
        dwave = self.results['dwave']
        gurobi = self.results['gurobi']
        
        # Optimality gap
        gap = (gurobi['objective_best'] - dwave['objective_mean']) / gurobi['objective_best'] * 100
        
        # Speedup
        speedup = gurobi['time_mean'] / dwave['time_mean']
        
        # Stability
        stability = dwave['objective_std'] / dwave['objective_mean'] * 100
        
        self.results['comparison'] = {
            "optimality_gap_pct": gap,
            "speedup_vs_gurobi": speedup,
            "dwave_stability_pct": stability,
            "meets_gap_target": gap < 5.0,
            "meets_time_target": dwave['time_mean'] < 60.0,
            "meets_stability_target": stability < 2.0
        }
    
    def generate_report(self) -> str:
        """
        Generate benchmark report.
        """
        comp = self.results['comparison']
        dwave = self.results['dwave']
        gurobi = self.results['gurobi']
        
        report = f"""
        ═══════════════════════════════════════════════════════════════
        QUANTUM BENCHMARK REPORT
        ═══════════════════════════════════════════════════════════════
        
        PROBLEM SIZE
        ────────────
        Variables:                 {self.problem.num_variables}
        Constraints:               {self.problem.num_constraints}
        
        D-WAVE HYBRID RESULTS
        ─────────────────────
        Objective (mean):          {dwave['objective_mean']:.2f}
        Objective (std):           {dwave['objective_std']:.2f}
        Time (mean):               {dwave['time_mean']:.2f}s
        Feasibility Rate:          {dwave['feasibility_rate']*100:.1f}%
        
        GUROBI RESULTS
        ──────────────
        Objective (optimal):       {gurobi['objective_best']:.2f}
        Time (mean):               {gurobi['time_mean']:.2f}s
        
        COMPARISON (PRD Targets)
        ────────────────────────
        Optimality Gap:            {comp['optimality_gap_pct']:.2f}%  (Target: < 5%) {'✓' if comp['meets_gap_target'] else '✗'}
        Time-to-Solution:          {dwave['time_mean']:.2f}s  (Target: < 60s) {'✓' if comp['meets_time_target'] else '✗'}
        Stability (CV):            {comp['dwave_stability_pct']:.2f}%  (Target: < 2%) {'✓' if comp['meets_stability_target'] else '✗'}
        Speedup vs Gurobi:         {comp['speedup_vs_gurobi']:.2f}x
        ═══════════════════════════════════════════════════════════════
        """
        return report
```

---

## 8.6 A/B Testing Framework

### 8.6.1 Shadow Mode Evaluation

```python
class ShadowModeEvaluator:
    """
    Evaluate model in shadow mode against human decisions.
    """
    
    def compute_agreement_rate(
        self,
        model_decisions: pd.Series,
        human_decisions: pd.Series
    ) -> dict:
        """
        Compute agreement between model and human decisions.
        """
        agreement = (model_decisions == human_decisions).mean()
        
        # Confusion matrix
        tp = ((model_decisions == 'MANUAL_REVIEW') & 
              (human_decisions == 'MANUAL_REVIEW')).sum()
        fp = ((model_decisions == 'MANUAL_REVIEW') & 
              (human_decisions == 'AUTO_APPROVE')).sum()
        fn = ((model_decisions == 'AUTO_APPROVE') & 
              (human_decisions == 'MANUAL_REVIEW')).sum()
        tn = ((model_decisions == 'AUTO_APPROVE') & 
              (human_decisions == 'AUTO_APPROVE')).sum()
        
        return {
            "overall_agreement": agreement,
            "true_positives": tp,
            "false_positives": fp,
            "false_negatives": fn,
            "true_negatives": tn,
            "precision_vs_human": tp / (tp + fp) if (tp + fp) > 0 else 0,
            "recall_vs_human": tp / (tp + fn) if (tp + fn) > 0 else 0,
            "ready_for_production": agreement > 0.80
        }
```

---

## 8.7 Success Gate Criteria

### Phase 1 Exit (Week 8)

| Criterion | Target | Validation |
|-----------|--------|------------|
| Data pipeline operational | >90% claim coverage | Data quality checks |
| Baseline fraud model | PR-AUC > 0.30 | Holdout evaluation |
| Dashboard deployed | Functional | User acceptance |

### Phase 2 Exit (Week 12)

| Criterion | Target | Validation |
|-----------|--------|------------|
| QUBO audit selection | <5% gap vs Gurobi | Benchmark suite |
| Ring discovery | Modularity >= Louvain | Benchmark suite |
| Benchmark report | Published | Peer review |

### Phase 3 Exit (Month 6)

| Criterion | Target | Validation |
|-----------|--------|------------|
| Shadow mode accuracy | >80% agreement | A/B analysis |
| Audit hit rate | >40% | Pilot results |
| Production readiness | Approved | Stakeholder sign-off |

---

*Next: [09_implementation_plan.md](./09_implementation_plan.md)*
