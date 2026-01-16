# 10. Risks and Mitigations

## Risk Assessment and Mitigation Strategies

---

## 10.1 Risk Overview Matrix

| Risk ID | Risk | Category | Likelihood | Impact | Risk Score | Mitigation Status |
|---------|------|----------|------------|--------|------------|-------------------|
| R1 | Data quality issues | Data | High | High | 🔴 Critical | Planned |
| R2 | NHA data access delays | Data | Medium | High | 🟠 High | Planned |
| R3 | Quantum solver underperformance | Technical | Medium | Medium | 🟡 Medium | Planned |
| R4 | Model drift / degradation | Technical | Medium | Medium | 🟡 Medium | Planned |
| R5 | Classical baseline insufficient | Technical | Low | High | 🟡 Medium | Planned |
| R6 | Stakeholder adoption resistance | Operational | Medium | Medium | 🟡 Medium | Planned |
| R7 | Regulatory / compliance issues | Compliance | Low | High | 🟡 Medium | Planned |
| R8 | Infrastructure scaling | Technical | Low | Medium | 🟢 Low | Planned |
| R9 | Key personnel departure | Organizational | Low | Medium | 🟢 Low | Planned |
| R10 | D-Wave service disruption | Technical | Low | Medium | 🟢 Low | Planned |

---

## 10.2 Detailed Risk Analysis

### R1: Data Quality Issues

**Description:** PM-JAY claims data may have inconsistencies, missing values, or errors that degrade model performance.

**Likelihood:** High - Healthcare data is notoriously messy

**Impact:** High - Garbage in, garbage out; models will fail

**Indicators:**
- Missing values > 5% in critical fields
- Inconsistent procedure codes
- Duplicate claims
- Temporal anomalies (future dates, negative durations)

**Mitigation Strategy:**
```
MITIGATION ACTIONS:
───────────────────
1. Comprehensive Data Quality Framework
   • Define validation rules for all fields
   • Automated quality checks in ingestion pipeline
   • Daily quality reports with alerts

2. Robust Preprocessing
   • Missing value imputation strategies
   • Outlier detection and handling
   • Deduplication logic

3. Graceful Degradation
   • Models trained to handle missing data
   • Confidence scores reflect data quality
   • Fallback to simpler rules when data poor

OWNER: Data Engineering Lead
TIMELINE: Implemented in Phase 1
```

**Contingency:** If data quality is below threshold, extend Phase 1 by 2 weeks for additional cleaning.

---

### R2: NHA Data Access Delays

**Description:** Government data partnerships may take longer than expected due to approvals, security reviews, or bureaucratic processes.

**Likelihood:** Medium - Common with government entities

**Impact:** High - Blocks all downstream work

**Indicators:**
- MOU signing delayed beyond Week 2
- Data delivery delayed beyond Week 4
- Incomplete data provided

**Mitigation Strategy:**
```
MITIGATION ACTIONS:
───────────────────
1. Early Engagement
   • Start partnership discussions pre-project
   • Engage through existing QGAI relationships
   • Prepare all security/compliance documentation upfront

2. Parallel Synthetic Data Development
   • Generate synthetic PM-JAY-like data
   • Use for pipeline development and testing
   • Ensure schema compatibility

3. Alternative Data Sources
   • Explore TPA data partnerships
   • Use publicly available healthcare datasets for model prototyping
   • Kaggle Medicare fraud datasets for algorithm validation

OWNER: Product Manager
TIMELINE: Contingency ready by Week 2
```

**Contingency:** 
- Synthetic data allows development to continue
- Pivot to TPA partnership if NHA stalls > 4 weeks

---

### R3: Quantum Solver Underperformance

**Description:** D-Wave hybrid solvers may not achieve <5% gap vs classical solvers or may not scale to required problem sizes.

**Likelihood:** Medium - Hybrid solvers are mature but problem-dependent

**Impact:** Medium - Quantum module value proposition weakened

**Indicators:**
- Optimality gap > 10% in initial tests
- Time-to-solution > 120s for N=1000
- High variance across runs (>5%)

**Mitigation Strategy:**
```
MITIGATION ACTIONS:
───────────────────
1. Classical Fallback Always Available
   • Gurobi MILP implementation maintained in parallel
   • OR-Tools as secondary fallback
   • Automatic failover in production

2. QUBO Formulation Optimization
   • Tune penalty coefficients empirically
   • Test multiple encodings (slack vs unbalanced penalization)
   • Consult D-Wave technical team

3. Problem Decomposition
   • Regional partitioning for large problems
   • Hierarchical solving for ring discovery
   • Warm-starting with classical heuristics

4. Honest Benchmarking
   • Report results transparently
   • Don't claim quantum advantage if gap > 5%
   • Focus on other value (interpretability, constraint handling)

OWNER: Quantum Engineering Lead
TIMELINE: Validated in Phase 2
```

**Contingency:**
- If quantum gap > 5%, use classical solver for production
- Position quantum as research/future value rather than MVP differentiator

---

### R4: Model Drift / Degradation

**Description:** Fraud patterns and claim distributions may shift over time, degrading model performance.

**Likelihood:** Medium - Expected in fraud detection

**Impact:** Medium - Gradual performance decline

**Indicators:**
- PR-AUC drops > 5% month-over-month
- Prediction distribution shifts significantly
- Feature distributions change

**Mitigation Strategy:**
```
MITIGATION ACTIONS:
───────────────────
1. Continuous Monitoring
   • Real-time model performance tracking
   • Feature distribution monitoring
   • Prediction distribution alerts

2. Automated Retraining Pipeline
   • Monthly retraining schedule
   • Triggered retraining if metrics degrade
   • A/B testing of new models before deployment

3. Concept Drift Detection
   • Statistical tests for distribution shifts
   • Window-based performance comparison
   • Early warning system

OWNER: ML Engineering Lead
TIMELINE: Monitoring from Phase 1, retraining from Phase 3
```

**Contingency:** Manual review of flagged cases if model degradation detected; emergency retraining within 48 hours.

---

### R5: Classical Baseline Insufficient

**Description:** Baseline fraud model may not achieve PR-AUC > 0.30 target, making the system ineffective.

**Likelihood:** Low - Standard ML techniques should achieve this

**Impact:** High - Core value proposition fails

**Indicators:**
- PR-AUC < 0.25 after initial training
- Poor precision-recall tradeoff
- Model overfitting to training data

**Mitigation Strategy:**
```
MITIGATION ACTIONS:
───────────────────
1. Extended Feature Engineering
   • Add domain expert-derived features
   • Network/graph features
   • Temporal pattern features

2. Model Ensemble
   • Combine XGBoost + LightGBM + Neural Network
   • Stacking or blending
   • Calibrated ensembles

3. Data Augmentation
   • SMOTE for minority class
   • Careful sampling strategies
   • Cost-sensitive learning

4. Expert Rules Integration
   • Hybrid rule-based + ML approach
   • Domain expert heuristics as features
   • Rule-based safety net

OWNER: ML Engineering Lead
TIMELINE: Extended Phase 1 if needed
```

**Contingency:** Extend Phase 1 by 4 weeks for intensive model improvement; bring in external ML consultant if needed.

---

### R6: Stakeholder Adoption Resistance

**Description:** Investigators, administrators, or hospitals may resist adopting the new system due to trust issues or workflow disruption.

**Likelihood:** Medium - Change management is always challenging

**Impact:** Medium - System deployed but not used effectively

**Indicators:**
- Low dashboard engagement
- High override rates in human-in-the-loop phase
- Negative feedback from investigators
- Hospitals filing complaints

**Mitigation Strategy:**
```
MITIGATION ACTIONS:
───────────────────
1. Early Stakeholder Engagement
   • Include investigators in requirements gathering
   • Regular feedback sessions
   • Pilot champions in each SHA

2. Explainability-First Design
   • Clear reason codes
   • Evidence cards for every flag
   • Transparent model explanations

3. Gradual Rollout
   • Shadow mode builds confidence
   • Human-in-the-loop allows control
   • Override tracking for improvement

4. Training and Support
   • Comprehensive user training
   • Dedicated support during pilot
   • Regular check-ins with users

OWNER: Product Manager
TIMELINE: Ongoing from Phase 1
```

**Contingency:** Extend pilot phase; additional training; customization based on feedback.

---

### R7: Regulatory / Compliance Issues

**Description:** The system may face challenges related to healthcare data privacy, algorithmic decision-making regulations, or audit trail requirements.

**Likelihood:** Low - Proactive compliance design

**Impact:** High - Could block deployment

**Indicators:**
- Privacy concerns raised by NHA
- Audit trail requirements not met
- Algorithmic accountability questions

**Mitigation Strategy:**
```
MITIGATION ACTIONS:
───────────────────
1. Privacy-by-Design
   • De-identification of beneficiary data
   • No PII in model features
   • Aggregated outputs only

2. Comprehensive Audit Trails
   • Log all model decisions with inputs
   • Maintain model versions and training data
   • Explainability for every prediction

3. Regulatory Consultation
   • Early engagement with NHA compliance
   • Legal review of system design
   • Documentation for audit purposes

4. Human Oversight
   • No fully automated rejections
   • Human review for high-stakes decisions
   • Appeal process maintained

OWNER: Compliance Lead / PM
TIMELINE: Pre-project and ongoing
```

**Contingency:** Modify system design based on regulatory feedback; add manual review steps if required.

---

### R8: Infrastructure Scaling

**Description:** System may not scale to handle peak claim volumes or batch processing windows.

**Likelihood:** Low - Standard cloud scaling

**Impact:** Medium - Service degradation during peaks

**Mitigation Strategy:**
```
MITIGATION ACTIONS:
───────────────────
1. Auto-scaling Infrastructure
   • Kubernetes with horizontal pod autoscaling
   • Database read replicas
   • Caching layer (Redis)

2. Performance Testing
   • Load testing before production
   • Capacity planning based on peak volumes
   • Stress testing for failure modes

3. Graceful Degradation
   • Queue-based processing for batch
   • Prioritization of real-time vs batch
   • Fallback to cached results if needed

OWNER: DevOps Lead
TIMELINE: Production readiness in Phase 3
```

---

### R9: Key Personnel Departure

**Description:** Critical team members may leave during the project.

**Likelihood:** Low

**Impact:** Medium - Knowledge loss, delays

**Mitigation Strategy:**
```
MITIGATION ACTIONS:
───────────────────
1. Knowledge Documentation
   • Comprehensive technical documentation
   • Code reviews and pair programming
   • Architecture decision records

2. Cross-Training
   • Multiple people trained on critical components
   • Regular knowledge sharing sessions
   • Rotation across modules

3. Retention
   • Competitive compensation
   • Engaging project work
   • Career development opportunities

OWNER: Engineering Manager
TIMELINE: Ongoing
```

---

### R10: D-Wave Service Disruption

**Description:** D-Wave Leap cloud service may experience outages or API changes.

**Likelihood:** Low - D-Wave has good SLA

**Impact:** Medium - Optimization module unavailable

**Mitigation Strategy:**
```
MITIGATION ACTIONS:
───────────────────
1. Classical Fallback
   • Gurobi/OR-Tools always available
   • Automatic failover on timeout/error
   • No single point of failure

2. Local Simulation
   • SimulatedAnnealingSampler for development
   • Can serve as emergency fallback

3. Multi-Region
   • If using AWS Braket, multiple regions available
   • D-Wave has multiple systems

OWNER: Quantum Engineering Lead
TIMELINE: Implemented in Phase 2
```

---

## 10.3 Risk Monitoring Dashboard

```python
class RiskMonitor:
    """
    Monitor risk indicators and generate alerts.
    """
    
    RISK_INDICATORS = {
        "R1": {
            "name": "Data Quality",
            "check": lambda: check_data_quality_metrics(),
            "threshold": 0.95,  # >95% quality score
            "severity": "critical"
        },
        "R3": {
            "name": "Quantum Solver Performance",
            "check": lambda: check_qubo_gap_vs_classical(),
            "threshold": 0.05,  # <5% gap
            "severity": "high"
        },
        "R4": {
            "name": "Model Performance",
            "check": lambda: get_current_pr_auc(),
            "threshold": 0.35,  # >0.35 PR-AUC
            "severity": "high"
        },
        "R6": {
            "name": "User Adoption",
            "check": lambda: get_dashboard_engagement(),
            "threshold": 0.70,  # >70% active users
            "severity": "medium"
        }
    }
    
    def generate_risk_report(self) -> dict:
        """Generate weekly risk status report."""
        report = {
            "generated_at": datetime.utcnow().isoformat(),
            "overall_status": "GREEN",
            "risks": []
        }
        
        for risk_id, config in self.RISK_INDICATORS.items():
            current_value = config["check"]()
            is_ok = current_value >= config["threshold"]
            
            report["risks"].append({
                "risk_id": risk_id,
                "name": config["name"],
                "current_value": current_value,
                "threshold": config["threshold"],
                "status": "OK" if is_ok else "ALERT",
                "severity": config["severity"]
            })
            
            if not is_ok and config["severity"] == "critical":
                report["overall_status"] = "RED"
            elif not is_ok and config["severity"] == "high":
                if report["overall_status"] != "RED":
                    report["overall_status"] = "YELLOW"
        
        return report
```

---

## 10.4 Escalation Matrix

| Severity | Response Time | Escalation To | Actions |
|----------|--------------|---------------|---------|
| 🔴 Critical | < 2 hours | CTO, PM | Stop affected work, emergency mitigation |
| 🟠 High | < 24 hours | Engineering Lead | Prioritize mitigation, daily status |
| 🟡 Medium | < 1 week | Team Lead | Plan mitigation, weekly tracking |
| 🟢 Low | < 1 month | Assigned Owner | Include in sprint planning |

---

## 10.5 Weekly Risk Review Checklist

```markdown
## Weekly Risk Review - [Date]

### Data Risks
- [ ] Data quality metrics reviewed
- [ ] Pipeline success rates checked
- [ ] Missing data trends analyzed

### Technical Risks
- [ ] Model performance metrics reviewed
- [ ] Quantum solver benchmarks checked (if in Phase 2+)
- [ ] System availability confirmed

### Operational Risks
- [ ] User feedback collected
- [ ] Adoption metrics reviewed
- [ ] Stakeholder concerns addressed

### New Risks
- [ ] Any new risks identified?
- [ ] Risk register updated?

### Action Items
- [ ] Previous action items status
- [ ] New action items assigned

### Overall Risk Status: [GREEN/YELLOW/RED]
```

---

*This concludes the PM-JAY Claims Risk Profiling PRD documentation.*
