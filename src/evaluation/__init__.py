"""
PM-JAY Risk Profiling Engine - Evaluation Module

Comprehensive evaluation framework for all system components.
"""

from .metrics import (
    ClassificationMetrics,
    OptimizationMetrics,
    compute_classification_metrics,
    compute_recall_at_precision,
    compute_lift_curve,
    compute_calibration_metrics,
    compute_audit_efficiency_metrics,
    compute_ring_detection_metrics
)
from .evaluator import (
    EvaluationReport,
    SystemEvaluator,
    run_quick_evaluation
)

__all__ = [
    # Metrics
    "ClassificationMetrics",
    "OptimizationMetrics",
    "compute_classification_metrics",
    "compute_recall_at_precision",
    "compute_lift_curve",
    "compute_calibration_metrics",
    "compute_audit_efficiency_metrics",
    "compute_ring_detection_metrics",
    # Evaluator
    "EvaluationReport",
    "SystemEvaluator",
    "run_quick_evaluation"
]
