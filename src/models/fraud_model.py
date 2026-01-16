"""
PM-JAY Risk Profiling Engine - Claim Fraud Detection Model

XGBoost-based binary classifier for claim fraud prediction with calibration.

Reference: PRD Section 06.2 - Claim Fraud Model
Open Source Inspiration: https://github.com/rohansoni634/Healthcare-Provider-Fraud-Detection-Analysis
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime
import pickle
from pathlib import Path

import xgboost as xgb
from sklearn.isotonic import IsotonicRegression
from sklearn.metrics import (
    precision_recall_curve,
    average_precision_score,
    roc_auc_score,
    brier_score_loss
)
import shap
from loguru import logger

from ..config import fraud_model_config, REASON_CODE_MAP


class ClaimFraudModel:
    """
    XGBoost model for claim fraud prediction with probability calibration.

    This model predicts the probability that a claim is fraudulent based on
    150+ engineered features. It uses isotonic regression for calibration
    to ensure well-calibrated probabilities suitable for risk ranking.

    Key Features:
    - XGBoost gradient boosting for high performance
    - Class imbalance handling via scale_pos_weight
    - Probability calibration for better Brier score
    - SHAP-based explanations for interpretability

    Reference: PRD Section 06.2
    Target Metrics:
    - PR-AUC > 0.35
    - Recall @ 30% Precision > 60%
    - Brier Score < 0.15
    """

    def __init__(self, config: Dict = None):
        """
        Initialize the fraud detection model.

        Args:
            config: Model configuration dictionary. Uses default if None.
        """
        self.config = config or self._get_default_config()
        self.model: Optional[xgb.Booster] = None
        self.calibrator: Optional[IsotonicRegression] = None
        self.feature_names: Optional[List[str]] = None
        self.version: str = "v1.0.0"
        self.trained_at: Optional[datetime] = None
        self.training_metrics: Dict = {}

        logger.info(f"ClaimFraudModel initialized (version={self.version})")

    def _get_default_config(self) -> Dict:
        """Get default XGBoost configuration from settings."""
        return {
            "n_estimators": fraud_model_config.n_estimators,
            "max_depth": fraud_model_config.max_depth,
            "learning_rate": fraud_model_config.learning_rate,
            "subsample": fraud_model_config.subsample,
            "colsample_bytree": fraud_model_config.colsample_bytree,
            "min_child_weight": fraud_model_config.min_child_weight,
            "scale_pos_weight": fraud_model_config.scale_pos_weight,
            "eval_metric": fraud_model_config.eval_metric,
            "early_stopping_rounds": fraud_model_config.early_stopping_rounds,
            "random_state": fraud_model_config.random_state,
            "objective": "binary:logistic",
            "tree_method": "hist"
        }

    def train(
        self,
        X_train: pd.DataFrame,
        y_train: pd.Series,
        X_val: pd.DataFrame,
        y_val: pd.Series,
        verbose: bool = True
    ) -> "ClaimFraudModel":
        """
        Train the fraud detection model.

        Args:
            X_train: Training features
            y_train: Training labels (0/1)
            X_val: Validation features
            y_val: Validation labels
            verbose: Whether to print training progress

        Returns:
            Self for method chaining
        """
        logger.info(f"Training ClaimFraudModel on {len(X_train)} samples...")
        logger.info(f"Positive rate: train={y_train.mean():.4f}, val={y_val.mean():.4f}")

        self.feature_names = list(X_train.columns)

        # Create DMatrix for XGBoost
        dtrain = xgb.DMatrix(X_train, label=y_train, feature_names=self.feature_names)
        dval = xgb.DMatrix(X_val, label=y_val, feature_names=self.feature_names)

        # Configure parameters
        params = {
            "max_depth": self.config["max_depth"],
            "learning_rate": self.config["learning_rate"],
            "subsample": self.config["subsample"],
            "colsample_bytree": self.config["colsample_bytree"],
            "min_child_weight": self.config["min_child_weight"],
            "scale_pos_weight": self.config["scale_pos_weight"],
            "eval_metric": self.config["eval_metric"],
            "objective": self.config["objective"],
            "tree_method": self.config["tree_method"],
            "seed": self.config["random_state"]
        }

        # Train model with early stopping
        evals = [(dtrain, "train"), (dval, "val")]
        self.model = xgb.train(
            params,
            dtrain,
            num_boost_round=self.config["n_estimators"],
            evals=evals,
            early_stopping_rounds=self.config["early_stopping_rounds"],
            verbose_eval=100 if verbose else 0
        )

        # Calibrate probabilities
        self._calibrate(X_val, y_val)

        # Store training metrics
        self.trained_at = datetime.utcnow()
        self.training_metrics = self._compute_metrics(X_val, y_val)

        logger.info(f"Training complete. PR-AUC={self.training_metrics['pr_auc']:.4f}")
        return self

    def _calibrate(self, X_val: pd.DataFrame, y_val: pd.Series) -> None:
        """
        Calibrate model probabilities using isotonic regression.

        Isotonic regression ensures monotonically increasing probabilities
        and improves Brier score calibration.
        """
        raw_probs = self.predict_proba_raw(X_val)
        self.calibrator = IsotonicRegression(out_of_bounds="clip")
        self.calibrator.fit(raw_probs, y_val)
        logger.info("Probability calibration complete")

    def predict_proba_raw(self, X: pd.DataFrame) -> np.ndarray:
        """
        Get raw (uncalibrated) probabilities.

        Args:
            X: Feature DataFrame

        Returns:
            Array of raw probabilities
        """
        if self.model is None:
            raise RuntimeError("Model not trained. Call train() first.")

        dmatrix = xgb.DMatrix(X, feature_names=self.feature_names)
        return self.model.predict(dmatrix)

    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        """
        Get calibrated fraud probabilities.

        Args:
            X: Feature DataFrame

        Returns:
            Array of calibrated probabilities in [0, 1]
        """
        raw = self.predict_proba_raw(X)

        if self.calibrator is not None:
            return self.calibrator.predict(raw)
        return raw

    def predict(self, X: pd.DataFrame, threshold: float = 0.5) -> np.ndarray:
        """
        Binary prediction with custom threshold.

        Args:
            X: Feature DataFrame
            threshold: Classification threshold (default 0.5)

        Returns:
            Array of binary predictions (0/1)
        """
        probs = self.predict_proba(X)
        return (probs >= threshold).astype(int)

    def _compute_metrics(self, X: pd.DataFrame, y: pd.Series) -> Dict[str, float]:
        """Compute evaluation metrics."""
        y_pred_proba = self.predict_proba(X)

        metrics = {
            "pr_auc": average_precision_score(y, y_pred_proba),
            "roc_auc": roc_auc_score(y, y_pred_proba),
            "brier_score": brier_score_loss(y, y_pred_proba),
            "positive_rate": y.mean()
        }

        # Recall at 30% precision
        precision, recall, _ = precision_recall_curve(y, y_pred_proba)
        valid_idx = precision >= 0.30
        if valid_idx.any():
            metrics["recall_at_precision_30"] = recall[valid_idx].max()
        else:
            metrics["recall_at_precision_30"] = 0.0

        return metrics

    def get_feature_importance(self, importance_type: str = "gain") -> Dict[str, float]:
        """
        Get feature importance scores.

        Args:
            importance_type: Type of importance ("gain", "weight", "cover")

        Returns:
            Dictionary mapping feature names to importance scores
        """
        if self.model is None:
            raise RuntimeError("Model not trained.")

        importance = self.model.get_score(importance_type=importance_type)
        return dict(sorted(importance.items(), key=lambda x: x[1], reverse=True))

    def explain_prediction(self, X_single: pd.DataFrame) -> Dict[str, Any]:
        """
        Generate SHAP-based explanation for a single prediction.

        Args:
            X_single: Single row DataFrame with features

        Returns:
            Dictionary with explanation details
        """
        if self.model is None:
            raise RuntimeError("Model not trained.")

        # Create SHAP explainer
        explainer = shap.TreeExplainer(self.model)
        shap_values = explainer.shap_values(X_single)

        # Get feature contributions
        contributions = list(zip(self.feature_names, shap_values[0]))
        sorted_contributions = sorted(contributions, key=lambda x: abs(x[1]), reverse=True)

        # Map to reason codes
        reason_codes = []
        for feature, contribution in sorted_contributions[:10]:
            if feature in REASON_CODE_MAP and abs(contribution) > 0.05:
                reason_codes.append(REASON_CODE_MAP[feature])

        return {
            "top_features": [
                {
                    "feature": f,
                    "contribution": float(c),
                    "value": float(X_single[f].values[0]) if f in X_single.columns else None
                }
                for f, c in sorted_contributions[:10]
            ],
            "reason_codes": reason_codes[:5],
            "base_value": float(explainer.expected_value),
            "prediction": float(self.predict_proba(X_single)[0])
        }

    def save(self, filepath: str) -> None:
        """
        Save model to disk.

        Args:
            filepath: Path to save model
        """
        path = Path(filepath)
        path.parent.mkdir(parents=True, exist_ok=True)

        model_data = {
            "model": self.model,
            "calibrator": self.calibrator,
            "feature_names": self.feature_names,
            "version": self.version,
            "trained_at": self.trained_at,
            "training_metrics": self.training_metrics,
            "config": self.config
        }

        with open(filepath, 'wb') as f:
            pickle.dump(model_data, f)

        logger.info(f"Model saved to {filepath}")

    @classmethod
    def load(cls, filepath: str) -> "ClaimFraudModel":
        """
        Load model from disk.

        Args:
            filepath: Path to saved model

        Returns:
            Loaded ClaimFraudModel instance
        """
        with open(filepath, 'rb') as f:
            model_data = pickle.load(f)

        instance = cls(config=model_data.get('config'))
        instance.model = model_data['model']
        instance.calibrator = model_data.get('calibrator')
        instance.feature_names = model_data['feature_names']
        instance.version = model_data.get('version', 'v1.0.0')
        instance.trained_at = model_data.get('trained_at')
        instance.training_metrics = model_data.get('training_metrics', {})

        logger.info(f"Model loaded from {filepath} (version={instance.version})")
        return instance

    def evaluate(self, X: pd.DataFrame, y: pd.Series) -> Dict[str, float]:
        """
        Evaluate model on a dataset.

        Args:
            X: Feature DataFrame
            y: True labels

        Returns:
            Dictionary of evaluation metrics
        """
        metrics = self._compute_metrics(X, y)

        # Check against targets
        metrics["meets_pr_auc_target"] = metrics["pr_auc"] > fraud_model_config.target_pr_auc
        metrics["meets_recall_target"] = metrics["recall_at_precision_30"] > fraud_model_config.target_recall_at_precision_30
        metrics["meets_brier_target"] = metrics["brier_score"] < fraud_model_config.target_brier_score

        return metrics

    def generate_evaluation_report(self, X: pd.DataFrame, y: pd.Series) -> str:
        """
        Generate human-readable evaluation report.

        Args:
            X: Feature DataFrame
            y: True labels

        Returns:
            Formatted report string
        """
        metrics = self.evaluate(X, y)

        check = lambda x: "PASS" if x else "FAIL"

        report = f"""
================================================================================
                        CLAIM FRAUD MODEL EVALUATION REPORT
================================================================================

Model Version: {self.version}
Trained At: {self.trained_at}
Evaluation Samples: {len(X)}
Positive Rate: {metrics['positive_rate']:.4f}

PRIMARY METRICS (PRD Targets)
--------------------------------------------------------------------------------
| Metric                    | Value    | Target   | Status |
|---------------------------|----------|----------|--------|
| PR-AUC                    | {metrics['pr_auc']:.4f}   | > 0.35   | {check(metrics['meets_pr_auc_target'])}   |
| Recall @ 30% Precision    | {metrics['recall_at_precision_30']:.4f}   | > 0.60   | {check(metrics['meets_recall_target'])}   |
| Brier Score               | {metrics['brier_score']:.4f}   | < 0.15   | {check(metrics['meets_brier_target'])}   |

SECONDARY METRICS
--------------------------------------------------------------------------------
| Metric                    | Value    |
|---------------------------|----------|
| ROC-AUC                   | {metrics['roc_auc']:.4f}   |

TOP 10 FEATURES BY IMPORTANCE
--------------------------------------------------------------------------------
"""
        importance = self.get_feature_importance()
        for i, (feature, score) in enumerate(list(importance.items())[:10], 1):
            report += f"| {i:2d}. {feature:<35} | {score:>10.2f} |\n"

        report += """
================================================================================
"""
        return report
