# 06. Classical ML Pipeline

## Gradient Boosting Models for Claim Fraud and Provider Risk Scoring

---

## 6.1 Overview

The classical ML pipeline is the **always-on, production-grade** foundation that:
- Predicts claim fraud probability in real-time
- Scores provider risk on rolling 30/90-day windows
- Generates explainable reason codes for investigators

This is the **core value delivery** mechanism - quantum modules enhance targeting but classical ML drives prediction.

---

## 6.2 Claim Fraud Model

### 6.2.1 Model Specification

| Attribute | Value |
|-----------|-------|
| **Algorithm** | XGBoost (gradient boosting) |
| **Task** | Binary classification |
| **Target** | `is_fraudulent` (0/1) |
| **Features** | 150 engineered features |
| **Training Window** | 12 months rolling |
| **Retraining Frequency** | Monthly |

### 6.2.2 Feature Categories

```python
FEATURE_CATEGORIES = {
    "temporal": [
        "hour_of_day",
        "day_of_week", 
        "is_weekend",
        "is_month_end",
        "days_since_last_claim",
        "claims_same_day",
        "claims_last_7d",
        "claims_last_30d",
        "claim_velocity_zscore",
    ],
    
    "amount": [
        "claim_amount",
        "claim_amount_log",
        "amount_zscore_provider",
        "amount_zscore_procedure",
        "amount_percentile_overall",
        "amount_percentile_provider",
        "amount_vs_package_rate",
    ],
    
    "clinical": [
        "length_of_stay",
        "los_zscore",
        "los_vs_procedure_median",
        "procedure_rarity_score",
        "procedure_frequency_provider",
        "diagnosis_procedure_match_score",
        "num_secondary_diagnoses",
        "chronic_condition_count",
        "age_procedure_compatibility",
    ],
    
    "provider_context": [
        "provider_claim_count_30d",
        "provider_total_amount_30d",
        "provider_avg_claim_amount",
        "provider_rejection_rate_30d",
        "provider_manual_review_rate",
        "provider_unique_procedures_30d",
        "provider_procedure_concentration",
        "provider_risk_score_current",
    ],
    
    "beneficiary_context": [
        "beneficiary_total_claims_12m",
        "beneficiary_unique_providers_12m",
        "beneficiary_claim_frequency",
        "beneficiary_amount_percentile",
        "beneficiary_anomaly_score",
    ],
    
    "network": [
        "provider_beneficiary_edge_count",
        "shared_beneficiary_with_flagged",
        "provider_degree_centrality",
        "provider_clustering_coefficient",
        "beneficiary_provider_diversity",
    ]
}
```

### 6.2.3 Model Training Pipeline

```python
import xgboost as xgb
from sklearn.model_selection import TimeSeriesSplit
from sklearn.calibration import CalibratedClassifierCV
from sklearn.metrics import precision_recall_curve, average_precision_score
import numpy as np

class ClaimFraudModel:
    """
    XGBoost model for claim fraud prediction with calibration.
    
    Inspired by healthcare fraud detection projects:
    - https://github.com/rohansoni634/Healthcare-Provider-Fraud-Detection-Analysis
    - https://github.com/suhitasva/Capstone_Project
    """
    
    def __init__(self, config=None):
        self.config = config or self._default_config()
        self.model = None
        self.calibrated_model = None
        self.feature_names = None
        self.version = None
        
    def _default_config(self):
        return {
            "n_estimators": 500,
            "max_depth": 6,
            "learning_rate": 0.05,
            "subsample": 0.8,
            "colsample_bytree": 0.8,
            "min_child_weight": 10,
            "scale_pos_weight": 10,  # Handle class imbalance
            "eval_metric": "aucpr",
            "early_stopping_rounds": 50,
            "random_state": 42
        }
    
    def train(self, X_train, y_train, X_val, y_val):
        """
        Train XGBoost model with early stopping.
        """
        self.feature_names = list(X_train.columns)
        
        # Create DMatrix for XGBoost
        dtrain = xgb.DMatrix(X_train, label=y_train, feature_names=self.feature_names)
        dval = xgb.DMatrix(X_val, label=y_val, feature_names=self.feature_names)
        
        # Train
        self.model = xgb.train(
            self.config,
            dtrain,
            num_boost_round=self.config["n_estimators"],
            evals=[(dtrain, "train"), (dval, "val")],
            early_stopping_rounds=self.config["early_stopping_rounds"],
            verbose_eval=100
        )
        
        # Calibrate probabilities using isotonic regression
        self._calibrate(X_val, y_val)
        
        return self
    
    def _calibrate(self, X_val, y_val):
        """
        Calibrate model probabilities for better Brier score.
        """
        from sklearn.isotonic import IsotonicRegression
        
        raw_probs = self.predict_proba_raw(X_val)
        self.calibrator = IsotonicRegression(out_of_bounds="clip")
        self.calibrator.fit(raw_probs, y_val)
    
    def predict_proba_raw(self, X):
        """Get raw (uncalibrated) probabilities."""
        dmatrix = xgb.DMatrix(X, feature_names=self.feature_names)
        return self.model.predict(dmatrix)
    
    def predict_proba(self, X):
        """Get calibrated probabilities."""
        raw = self.predict_proba_raw(X)
        return self.calibrator.predict(raw)
    
    def predict(self, X, threshold=0.5):
        """Binary prediction with custom threshold."""
        probs = self.predict_proba(X)
        return (probs >= threshold).astype(int)
    
    def get_feature_importance(self, importance_type="gain"):
        """Get feature importance scores."""
        importance = self.model.get_score(importance_type=importance_type)
        return dict(sorted(importance.items(), key=lambda x: x[1], reverse=True))
    
    def explain_prediction(self, X_single):
        """
        Generate SHAP-based explanation for a single prediction.
        """
        import shap
        
        explainer = shap.TreeExplainer(self.model)
        shap_values = explainer.shap_values(X_single)
        
        # Top contributing features
        feature_contributions = list(zip(self.feature_names, shap_values[0]))
        sorted_contributions = sorted(feature_contributions, key=lambda x: abs(x[1]), reverse=True)
        
        return {
            "top_features": [
                {"feature": f, "contribution": float(c), "value": float(X_single[f].values[0])}
                for f, c in sorted_contributions[:10]
            ],
            "base_value": float(explainer.expected_value),
            "prediction": float(self.predict_proba(X_single)[0])
        }


def train_fraud_model_pipeline(claims_df, labels_df, config=None):
    """
    End-to-end training pipeline with time-series split.
    """
    # Merge claims with labels
    data = claims_df.merge(labels_df, on="claim_id")
    data = data.sort_values("claim_submission_ts")
    
    # Feature columns
    feature_cols = [c for c in data.columns if c in sum(FEATURE_CATEGORIES.values(), [])]
    X = data[feature_cols]
    y = data["is_fraudulent"]
    
    # Time-series split (train on past, validate on future)
    split_idx = int(len(data) * 0.8)
    X_train, X_val = X.iloc[:split_idx], X.iloc[split_idx:]
    y_train, y_val = y.iloc[:split_idx], y.iloc[split_idx:]
    
    # Train model
    model = ClaimFraudModel(config)
    model.train(X_train, y_train, X_val, y_val)
    
    # Evaluate
    y_pred_proba = model.predict_proba(X_val)
    pr_auc = average_precision_score(y_val, y_pred_proba)
    
    print(f"PR-AUC: {pr_auc:.4f}")
    
    return model, {"pr_auc": pr_auc}
```

### 6.2.4 Inference Pipeline

```python
class ClaimScoringService:
    """
    Production inference service for claim fraud scoring.
    """
    
    def __init__(self, model_path: str):
        self.model = self._load_model(model_path)
        self.feature_pipeline = self._load_feature_pipeline()
        
    def score_claim(self, claim_data: dict) -> dict:
        """
        Score a single claim and return fraud probability + explanation.
        """
        # Feature extraction
        features = self.feature_pipeline.transform(claim_data)
        
        # Prediction
        fraud_prob = float(self.model.predict_proba(features)[0])
        
        # Routing decision
        routing = self._determine_routing(fraud_prob)
        
        # Explanation
        explanation = self.model.explain_prediction(features)
        
        # Reason codes
        reason_codes = self._generate_reason_codes(explanation["top_features"])
        
        return {
            "claim_id": claim_data["claim_id"],
            "fraud_probability": fraud_prob,
            "routing_decision": routing["decision"],
            "confidence": routing["confidence"],
            "reason_codes": reason_codes,
            "top_features": explanation["top_features"][:5],
            "model_version": self.model.version
        }
    
    def _determine_routing(self, fraud_prob: float) -> dict:
        """
        Determine claim routing based on fraud probability.
        """
        if fraud_prob < 0.2:
            return {"decision": "AUTO_APPROVE", "confidence": "HIGH"}
        elif fraud_prob < 0.5:
            return {"decision": "AUTO_APPROVE", "confidence": "MEDIUM"}
        elif fraud_prob < 0.7:
            return {"decision": "MANUAL_REVIEW", "confidence": "MEDIUM"}
        else:
            return {"decision": "MANUAL_REVIEW", "confidence": "HIGH"}
    
    def _generate_reason_codes(self, top_features: list) -> list:
        """
        Map top features to human-readable reason codes.
        """
        REASON_CODE_MAP = {
            "amount_zscore_provider": "AMOUNT_ANOMALY",
            "claim_velocity_zscore": "HIGH_CLAIM_FREQUENCY",
            "procedure_rarity_score": "RARE_PROCEDURE",
            "los_zscore": "UNUSUAL_LENGTH_OF_STAY",
            "diagnosis_procedure_match_score": "DIAGNOSIS_MISMATCH",
            "provider_rejection_rate_30d": "HIGH_REJECTION_PROVIDER",
            "beneficiary_anomaly_score": "SUSPICIOUS_BENEFICIARY",
            "shared_beneficiary_with_flagged": "NETWORK_RISK",
        }
        
        codes = []
        for feature_info in top_features:
            feature = feature_info["feature"]
            if feature in REASON_CODE_MAP and feature_info["contribution"] > 0.1:
                codes.append(REASON_CODE_MAP[feature])
        
        return codes[:5]  # Top 5 reason codes
```

---

## 6.3 Provider Risk Model

### 6.3.1 Model Specification

| Attribute | Value |
|-----------|-------|
| **Algorithm** | LightGBM + Time-series aggregation |
| **Task** | Risk scoring (0-1) |
| **Features** | 80 provider-level features |
| **Window** | Rolling 30/90-day |
| **Update Frequency** | Weekly |

### 6.3.2 Provider Risk Score Components

```python
class ProviderRiskScorer:
    """
    Multi-component provider risk scoring.
    """
    
    def __init__(self):
        self.volume_model = None
        self.amount_model = None
        self.pattern_model = None
        self.network_model = None
        self.weights = {
            "volume": 0.20,
            "amount": 0.25,
            "pattern": 0.30,
            "network": 0.25
        }
    
    def compute_risk_score(self, provider_features: dict) -> dict:
        """
        Compute composite risk score from multiple components.
        """
        scores = {
            "volume": self._score_volume(provider_features),
            "amount": self._score_amount(provider_features),
            "pattern": self._score_pattern(provider_features),
            "network": self._score_network(provider_features)
        }
        
        # Weighted composite
        composite = sum(
            scores[component] * self.weights[component]
            for component in scores
        )
        
        # Risk tier classification
        tier = self._classify_tier(composite)
        
        return {
            "provider_id": provider_features["provider_id"],
            "risk_score_composite": composite,
            "risk_score_volume": scores["volume"],
            "risk_score_amount": scores["amount"],
            "risk_score_pattern": scores["pattern"],
            "risk_score_network": scores["network"],
            "risk_tier": tier,
            "audit_priority": self._compute_priority(composite, provider_features)
        }
    
    def _score_volume(self, features: dict) -> float:
        """
        Score based on claim volume anomalies.
        """
        # Z-score of claim count vs peers
        volume_zscore = features.get("claim_zscore_vs_peers", 0)
        
        # Sigmoid transformation
        return 1 / (1 + np.exp(-volume_zscore))
    
    def _score_amount(self, features: dict) -> float:
        """
        Score based on amount patterns.
        """
        amount_zscore = features.get("amount_zscore_vs_peers", 0)
        amount_trend = features.get("amount_change_pct", 0)
        
        # Combine z-score and trend
        raw_score = 0.6 * (1 / (1 + np.exp(-amount_zscore))) + \
                    0.4 * (1 / (1 + np.exp(-amount_trend * 10)))
        
        return raw_score
    
    def _score_pattern(self, features: dict) -> float:
        """
        Score based on behavioral patterns (drift, procedure mix).
        """
        procedure_drift = features.get("procedure_mix_drift", 0)
        rejection_rate = features.get("rejection_rate_30d", 0)
        
        return 0.5 * procedure_drift + 0.5 * rejection_rate
    
    def _score_network(self, features: dict) -> float:
        """
        Score based on network/graph signals.
        """
        degree = features.get("degree_centrality", 0)
        clustering = features.get("clustering_coefficient", 0)
        flagged_connections = features.get("connections_to_flagged", 0)
        
        # High degree + low clustering + flagged connections = suspicious
        return 0.3 * degree + 0.3 * (1 - clustering) + 0.4 * flagged_connections
    
    def _classify_tier(self, composite: float) -> str:
        """Classify risk tier."""
        if composite >= 0.7:
            return "HIGH"
        elif composite >= 0.4:
            return "MEDIUM"
        else:
            return "LOW"
    
    def _compute_priority(self, composite: float, features: dict) -> int:
        """
        Compute audit priority (1 = highest).
        
        Combines risk score with expected recovery.
        """
        expected_recovery = features.get("avg_claim_amount_30d", 0) * \
                           features.get("claim_count_30d", 0) * \
                           composite
        
        # Will be ranked later
        return expected_recovery
```

---

## 6.4 Model Monitoring

### 6.4.1 Monitoring Metrics

```python
class ModelMonitor:
    """
    Production model monitoring for drift detection.
    """
    
    def __init__(self, model_name: str):
        self.model_name = model_name
        self.baseline_metrics = None
        self.alert_thresholds = {
            "pr_auc_drop": 0.05,  # Alert if PR-AUC drops by 5%
            "prediction_drift": 0.10,  # Alert if prediction distribution shifts
            "feature_drift": 0.15,  # Alert if feature distribution shifts
        }
    
    def compute_metrics(self, y_true, y_pred, features_df) -> dict:
        """
        Compute monitoring metrics.
        """
        from scipy import stats
        
        metrics = {
            "pr_auc": average_precision_score(y_true, y_pred),
            "prediction_mean": np.mean(y_pred),
            "prediction_std": np.std(y_pred),
            "positive_rate": np.mean(y_true),
        }
        
        # Feature statistics
        for col in features_df.columns[:10]:  # Top 10 features
            metrics[f"feature_{col}_mean"] = features_df[col].mean()
            metrics[f"feature_{col}_std"] = features_df[col].std()
        
        return metrics
    
    def check_drift(self, current_metrics: dict) -> list:
        """
        Check for model drift and return alerts.
        """
        alerts = []
        
        if self.baseline_metrics is None:
            return alerts
        
        # PR-AUC drop
        pr_auc_drop = self.baseline_metrics["pr_auc"] - current_metrics["pr_auc"]
        if pr_auc_drop > self.alert_thresholds["pr_auc_drop"]:
            alerts.append({
                "type": "PERFORMANCE_DEGRADATION",
                "metric": "pr_auc",
                "baseline": self.baseline_metrics["pr_auc"],
                "current": current_metrics["pr_auc"],
                "severity": "HIGH"
            })
        
        # Prediction distribution shift
        pred_shift = abs(
            current_metrics["prediction_mean"] - self.baseline_metrics["prediction_mean"]
        ) / self.baseline_metrics["prediction_std"]
        
        if pred_shift > self.alert_thresholds["prediction_drift"]:
            alerts.append({
                "type": "PREDICTION_DRIFT",
                "metric": "prediction_mean",
                "shift": pred_shift,
                "severity": "MEDIUM"
            })
        
        return alerts
```

---

## 6.5 Explainability Engine

### 6.5.1 Evidence Card Generation

```python
class EvidenceCardGenerator:
    """
    Generate investigator-ready evidence cards.
    
    Based on PRD requirement: "Evidence card for investigators"
    """
    
    def generate_claim_evidence(self, claim_id: str, score_result: dict) -> dict:
        """
        Generate evidence card for a flagged claim.
        """
        claim_data = self._fetch_claim_data(claim_id)
        provider_data = self._fetch_provider_data(claim_data["provider_id"])
        
        return {
            "evidence_id": f"EVD-{claim_id}",
            "generated_at": datetime.utcnow().isoformat(),
            
            "claim_summary": {
                "claim_id": claim_id,
                "provider_name": provider_data["provider_name"],
                "procedure": claim_data["procedure_code"],
                "amount": claim_data["claim_amount"],
                "fraud_probability": score_result["fraud_probability"],
            },
            
            "risk_factors": [
                {
                    "factor": self._feature_to_risk_factor(f["feature"]),
                    "description": self._generate_description(f),
                    "severity": self._compute_severity(f["contribution"])
                }
                for f in score_result["top_features"]
            ],
            
            "provider_context": {
                "risk_tier": provider_data.get("risk_tier"),
                "total_claims_30d": provider_data.get("claim_count_30d"),
                "rejection_rate": provider_data.get("rejection_rate_30d"),
                "previous_audits": self._fetch_audit_history(claim_data["provider_id"])
            },
            
            "recommended_actions": self._generate_recommendations(score_result),
            
            "supporting_claims": self._fetch_similar_claims(claim_id, limit=5)
        }
    
    def _feature_to_risk_factor(self, feature: str) -> str:
        """Map feature name to human-readable risk factor."""
        MAPPING = {
            "amount_zscore_provider": "Unusual Claim Amount",
            "claim_velocity_zscore": "High Claim Frequency",
            "procedure_rarity_score": "Rare Procedure Pattern",
            "diagnosis_procedure_match_score": "Diagnosis-Procedure Mismatch",
            "los_zscore": "Unusual Length of Stay",
            "shared_beneficiary_with_flagged": "Network Connection to Flagged Entities",
        }
        return MAPPING.get(feature, feature.replace("_", " ").title())
    
    def _generate_description(self, feature_info: dict) -> str:
        """Generate human-readable description of risk factor."""
        templates = {
            "amount_zscore_provider": f"Claim amount is {abs(feature_info['value']):.1f} standard deviations from provider's typical claims",
            "claim_velocity_zscore": f"Provider submitted {feature_info['value']:.0f}x more claims than usual in recent period",
            "procedure_rarity_score": f"This procedure is performed by only {(1-feature_info['value'])*100:.0f}% of similar providers",
        }
        return templates.get(feature_info["feature"], f"Anomaly detected in {feature_info['feature']}")
    
    def _generate_recommendations(self, score_result: dict) -> list:
        """Generate action recommendations."""
        recommendations = []
        
        if score_result["fraud_probability"] > 0.8:
            recommendations.append("Immediate detailed audit recommended")
        
        if "NETWORK_RISK" in score_result.get("reason_codes", []):
            recommendations.append("Investigate connected providers and beneficiaries")
        
        if "RARE_PROCEDURE" in score_result.get("reason_codes", []):
            recommendations.append("Verify medical necessity documentation")
        
        return recommendations
```

---

## 6.6 Success Metrics (from PRD)

### Model Metrics Targets

| Metric | Target | Current | Status |
|--------|--------|---------|--------|
| **PR-AUC** | > 0.35 | TBD | 🔄 |
| **Recall @ 30% Precision** | > 60% | TBD | 🔄 |
| **Brier Score** | < 0.15 | TBD | 🔄 |

---

*Next: [07_api_specification.md](./07_api_specification.md)*
