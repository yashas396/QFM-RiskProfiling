"""
PM-JAY Risk Profiling Engine - Evaluation Metrics

Comprehensive metrics for fraud detection and optimization evaluation.
Reference: PRD Section 06.4 - Success Criteria
"""

from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
import numpy as np
from sklearn.metrics import (
    precision_recall_curve,
    average_precision_score,
    roc_auc_score,
    brier_score_loss,
    confusion_matrix,
    precision_score,
    recall_score,
    f1_score
)
from loguru import logger


@dataclass
class ClassificationMetrics:
    """Classification model evaluation metrics."""

    # Core metrics
    roc_auc: float = 0.0
    pr_auc: float = 0.0
    brier_score: float = 0.0

    # At threshold metrics
    precision: float = 0.0
    recall: float = 0.0
    f1: float = 0.0

    # Confusion matrix
    true_positives: int = 0
    true_negatives: int = 0
    false_positives: int = 0
    false_negatives: int = 0

    # PRD targets
    target_pr_auc: float = 0.35
    target_recall_at_precision_30: float = 0.60
    target_brier_score: float = 0.15

    def meets_prd_targets(self) -> Dict[str, bool]:
        """Check if metrics meet PRD success criteria."""
        return {
            "pr_auc": self.pr_auc >= self.target_pr_auc,
            "brier_score": self.brier_score <= self.target_brier_score
        }


@dataclass
class OptimizationMetrics:
    """Quantum/classical optimization metrics."""

    # Solution quality
    objective_value: float = 0.0
    objective_mean: float = 0.0
    objective_std: float = 0.0
    is_feasible: bool = True

    # Performance
    solve_time_seconds: float = 0.0

    # Comparison
    gap_vs_classical: float = 0.0
    speedup: float = 0.0

    # PRD targets
    target_gap: float = 0.05  # < 5%
    target_time: float = 60.0  # < 60 seconds
    target_stability: float = 0.02  # < 2% CV

    def meets_prd_targets(self) -> Dict[str, bool]:
        """Check if metrics meet PRD success criteria."""
        cv = self.objective_std / max(self.objective_mean, 1e-10) if self.objective_mean > 0 else 0
        return {
            "optimality_gap": self.gap_vs_classical <= self.target_gap,
            "time_to_solution": self.solve_time_seconds <= self.target_time,
            "stability": cv <= self.target_stability,
            "feasibility": self.is_feasible
        }


def compute_classification_metrics(
    y_true: np.ndarray,
    y_proba: np.ndarray,
    threshold: float = 0.5
) -> ClassificationMetrics:
    """
    Compute comprehensive classification metrics.

    Args:
        y_true: Ground truth labels (0/1)
        y_proba: Predicted probabilities
        threshold: Decision threshold

    Returns:
        ClassificationMetrics dataclass
    """
    metrics = ClassificationMetrics()

    # Probabilistic metrics
    try:
        metrics.roc_auc = roc_auc_score(y_true, y_proba)
    except ValueError:
        metrics.roc_auc = 0.5

    metrics.pr_auc = average_precision_score(y_true, y_proba)
    metrics.brier_score = brier_score_loss(y_true, y_proba)

    # Threshold-based metrics
    y_pred = (y_proba >= threshold).astype(int)

    metrics.precision = precision_score(y_true, y_pred, zero_division=0)
    metrics.recall = recall_score(y_true, y_pred, zero_division=0)
    metrics.f1 = f1_score(y_true, y_pred, zero_division=0)

    # Confusion matrix
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    metrics.true_positives = int(tp)
    metrics.true_negatives = int(tn)
    metrics.false_positives = int(fp)
    metrics.false_negatives = int(fn)

    return metrics


def compute_recall_at_precision(
    y_true: np.ndarray,
    y_proba: np.ndarray,
    target_precision: float = 0.30
) -> Tuple[float, float]:
    """
    Compute recall at a given precision target.

    Args:
        y_true: Ground truth labels
        y_proba: Predicted probabilities
        target_precision: Target precision level

    Returns:
        Tuple of (recall, actual_precision) at the target
    """
    precision, recall, thresholds = precision_recall_curve(y_true, y_proba)

    # Find threshold where precision >= target
    valid_idx = precision >= target_precision
    if not np.any(valid_idx):
        return 0.0, 0.0

    # Get the highest recall among valid precisions
    best_idx = np.argmax(recall[:-1][valid_idx[:-1]])
    valid_indices = np.where(valid_idx[:-1])[0]

    if len(valid_indices) > 0:
        idx = valid_indices[np.argmax(recall[:-1][valid_idx[:-1]])]
        return recall[idx], precision[idx]

    return 0.0, 0.0


def compute_lift_curve(
    y_true: np.ndarray,
    y_proba: np.ndarray,
    n_bins: int = 10
) -> Dict[str, List[float]]:
    """
    Compute lift curve for fraud detection.

    Args:
        y_true: Ground truth labels
        y_proba: Predicted probabilities
        n_bins: Number of decile bins

    Returns:
        Dict with decile, lift, and cumulative capture rate
    """
    # Sort by probability descending
    sorted_idx = np.argsort(y_proba)[::-1]
    y_sorted = y_true[sorted_idx]

    # Compute cumulative fraud capture
    n = len(y_true)
    total_fraud = np.sum(y_true)
    bin_size = n // n_bins

    deciles = []
    lifts = []
    capture_rates = []
    cumulative_fraud = 0

    for i in range(n_bins):
        start = i * bin_size
        end = (i + 1) * bin_size if i < n_bins - 1 else n

        bin_fraud = np.sum(y_sorted[start:end])
        cumulative_fraud += bin_fraud

        # Expected fraud in random selection
        expected_fraud = total_fraud * (end - start) / n

        deciles.append((i + 1) * 10)
        lifts.append(bin_fraud / max(expected_fraud, 1e-10))
        capture_rates.append(cumulative_fraud / max(total_fraud, 1e-10))

    return {
        "decile": deciles,
        "lift": lifts,
        "cumulative_capture_rate": capture_rates
    }


def compute_calibration_metrics(
    y_true: np.ndarray,
    y_proba: np.ndarray,
    n_bins: int = 10
) -> Dict[str, Any]:
    """
    Compute probability calibration metrics.

    Args:
        y_true: Ground truth labels
        y_proba: Predicted probabilities
        n_bins: Number of calibration bins

    Returns:
        Dict with calibration curve data
    """
    bin_edges = np.linspace(0, 1, n_bins + 1)
    bin_centers = []
    observed_rates = []
    bin_counts = []

    for i in range(n_bins):
        mask = (y_proba >= bin_edges[i]) & (y_proba < bin_edges[i + 1])
        if np.sum(mask) > 0:
            bin_centers.append((bin_edges[i] + bin_edges[i + 1]) / 2)
            observed_rates.append(np.mean(y_true[mask]))
            bin_counts.append(int(np.sum(mask)))

    # Expected calibration error (ECE)
    ece = 0.0
    total_samples = len(y_true)
    for i, count in enumerate(bin_counts):
        ece += (count / total_samples) * abs(observed_rates[i] - bin_centers[i])

    return {
        "bin_centers": bin_centers,
        "observed_rates": observed_rates,
        "bin_counts": bin_counts,
        "expected_calibration_error": ece,
        "brier_score": brier_score_loss(y_true, y_proba)
    }


def compute_audit_efficiency_metrics(
    selected_providers: List[str],
    true_fraud_providers: List[str],
    all_providers: List[str],
    expected_recovery: Dict[str, float],
    actual_recovery: Optional[Dict[str, float]] = None
) -> Dict[str, float]:
    """
    Compute audit selection efficiency metrics.

    Args:
        selected_providers: Providers selected for audit
        true_fraud_providers: Actually fraudulent providers
        all_providers: All provider IDs
        expected_recovery: Expected recovery per provider
        actual_recovery: Actual recovery if available

    Returns:
        Dict with efficiency metrics
    """
    selected_set = set(selected_providers)
    fraud_set = set(true_fraud_providers)

    # Selection precision/recall
    true_positives = len(selected_set & fraud_set)

    precision = true_positives / max(len(selected_set), 1)
    recall = true_positives / max(len(fraud_set), 1)

    # Coverage metrics
    fraud_captured = true_positives
    fraud_missed = len(fraud_set - selected_set)

    # Recovery metrics
    expected_total = sum(expected_recovery.get(p, 0) for p in selected_providers)
    actual_total = sum(actual_recovery.get(p, 0) for p in selected_providers) if actual_recovery else 0

    return {
        "selection_precision": precision,
        "selection_recall": recall,
        "fraud_captured": fraud_captured,
        "fraud_missed": fraud_missed,
        "expected_recovery": expected_total,
        "actual_recovery": actual_total,
        "recovery_ratio": actual_total / max(expected_total, 1) if actual_recovery else None
    }


def compute_ring_detection_metrics(
    detected_communities: Dict[int, List[str]],
    true_rings: List[List[str]],
    modularity_score: float
) -> Dict[str, float]:
    """
    Compute ring detection quality metrics.

    Args:
        detected_communities: Detected community assignments
        true_rings: Ground truth fraud rings
        modularity_score: Modularity of detected partition

    Returns:
        Dict with ring detection metrics
    """
    # Flatten true rings to set of fraudulent entities
    true_ring_entities = set()
    for ring in true_rings:
        true_ring_entities.update(ring)

    # Find communities that overlap with true rings
    detected_ring_entities = set()
    ring_overlap_scores = []

    for comm_id, members in detected_communities.items():
        member_set = set(members)
        overlap = len(member_set & true_ring_entities)

        if overlap > 0:
            detected_ring_entities.update(members)
            # Jaccard similarity with best matching true ring
            best_jaccard = 0
            for true_ring in true_rings:
                true_set = set(true_ring)
                jaccard = len(member_set & true_set) / max(len(member_set | true_set), 1)
                best_jaccard = max(best_jaccard, jaccard)
            ring_overlap_scores.append(best_jaccard)

    # Metrics
    precision = len(detected_ring_entities & true_ring_entities) / max(len(detected_ring_entities), 1)
    recall = len(detected_ring_entities & true_ring_entities) / max(len(true_ring_entities), 1)
    f1 = 2 * precision * recall / max(precision + recall, 1e-10)

    return {
        "ring_precision": precision,
        "ring_recall": recall,
        "ring_f1": f1,
        "modularity": modularity_score,
        "avg_ring_jaccard": np.mean(ring_overlap_scores) if ring_overlap_scores else 0,
        "num_detected_communities": len(detected_communities),
        "num_true_rings": len(true_rings)
    }
