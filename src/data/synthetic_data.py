"""
PM-JAY Risk Profiling Engine - Synthetic Data Generator

Generates realistic synthetic data for development and testing.
This allows development to proceed while NHA data partnership is finalized.

Reference: PRD Section 10.2 - R2: NHA Data Access Delays Mitigation
"""

import random
import string
from datetime import date, datetime, timedelta
from typing import Dict, List, Optional, Tuple
import numpy as np
import pandas as pd
from loguru import logger

from .schemas import (
    Claim, Provider, BeneficiaryFeatures, AuditOutcome,
    ClaimStatus, ProviderType, CityTier, AuditType, AuditOutcomeType, FraudType
)


class SyntheticDataGenerator:
    """
    Generate synthetic PM-JAY-like data for development.

    This generator creates realistic data distributions based on
    publicly available healthcare statistics from India.

    Usage:
        generator = SyntheticDataGenerator(seed=42)
        providers = generator.generate_providers(n=1000)
        claims = generator.generate_claims(n=10000, providers=providers)
    """

    # Indian state codes
    STATE_CODES = [
        "AN", "AP", "AR", "AS", "BR", "CG", "CH", "DD", "DL", "GA",
        "GJ", "HP", "HR", "JH", "JK", "KA", "KL", "LA", "LD", "MH",
        "ML", "MN", "MP", "MZ", "NL", "OD", "PB", "PY", "RJ", "SK",
        "TN", "TS", "TR", "UK", "UP", "WB"
    ]

    # Sample procedure codes (simplified)
    PROCEDURE_CODES = [
        "P001", "P002", "P003", "P004", "P005",  # General
        "P101", "P102", "P103", "P104", "P105",  # Cardiac
        "P201", "P202", "P203", "P204", "P205",  # Orthopedic
        "P301", "P302", "P303", "P304", "P305",  # Oncology
        "P401", "P402", "P403", "P404", "P405",  # Maternity
        "P501", "P502", "P503", "P504", "P505",  # Eye/ENT
    ]

    # ICD codes (simplified)
    ICD_CODES = [
        "J18.9", "I21.9", "K80.2", "O80", "C50.9",
        "S72.0", "E11.9", "N18.9", "M54.5", "G40.9"
    ]

    # Specialties
    SPECIALTIES = [
        "General Medicine", "Cardiology", "Orthopedics",
        "Oncology", "Obstetrics", "Ophthalmology",
        "ENT", "Neurology", "Nephrology", "Gastroenterology"
    ]

    def __init__(self, seed: int = 42):
        """Initialize generator with random seed for reproducibility."""
        self.seed = seed
        np.random.seed(seed)
        random.seed(seed)
        logger.info(f"SyntheticDataGenerator initialized with seed={seed}")

    def _generate_id(self, prefix: str, length: int = 8) -> str:
        """Generate a random ID with prefix."""
        suffix = ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))
        return f"{prefix}-{suffix}"

    def generate_providers(self, n: int = 1000) -> pd.DataFrame:
        """
        Generate synthetic provider data.

        Args:
            n: Number of providers to generate

        Returns:
            DataFrame with provider records

        Distribution based on PM-JAY statistics:
        - ~60% private, ~30% public, ~10% trust
        - Geographic spread across states
        - Bed count: 10-500 range
        """
        logger.info(f"Generating {n} synthetic providers...")

        providers = []
        for i in range(n):
            state = random.choice(self.STATE_CODES)
            provider_type = np.random.choice(
                [ProviderType.PRIVATE, ProviderType.PUBLIC, ProviderType.TRUST],
                p=[0.6, 0.3, 0.1]
            )
            city_tier = np.random.choice(
                [CityTier.TIER1, CityTier.TIER2, CityTier.TIER3, CityTier.TIER4],
                p=[0.15, 0.25, 0.35, 0.25]
            )

            # Bed count depends on provider type and tier
            base_beds = {
                ProviderType.PUBLIC: 100,
                ProviderType.PRIVATE: 50,
                ProviderType.TRUST: 75
            }[provider_type]

            tier_multiplier = {
                CityTier.TIER1: 2.0,
                CityTier.TIER2: 1.5,
                CityTier.TIER3: 1.0,
                CityTier.TIER4: 0.7
            }[city_tier]

            bed_count = int(base_beds * tier_multiplier * np.random.uniform(0.5, 2.0))
            bed_count = max(10, min(500, bed_count))

            provider = {
                "provider_id": f"HOSP-{state}-{i:05d}",
                "provider_name": f"{state} Hospital {i+1}",
                "provider_type": provider_type.value,
                "specialty_primary": random.choice(self.SPECIALTIES),
                "specialties": random.sample(self.SPECIALTIES, k=min(4, np.random.poisson(2) + 1)),
                "state_code": state,
                "district_code": f"{state}-D{random.randint(1, 20):02d}",
                "city_tier": city_tier.value,
                "region_id": f"R-{state}-{random.randint(1, 5)}",
                "bed_count": bed_count,
                "empanelment_date": date(2018, 1, 1) + timedelta(days=random.randint(0, 2000)),
                "accreditation_status": np.random.choice(["NABH", "NABL", "NONE"], p=[0.2, 0.3, 0.5]),
                "current_risk_score": None,  # Will be computed
            }
            providers.append(provider)

        df = pd.DataFrame(providers)
        logger.info(f"Generated {len(df)} providers across {df['state_code'].nunique()} states")
        return df

    def generate_beneficiaries(self, n: int = 5000) -> pd.DataFrame:
        """
        Generate synthetic beneficiary features.

        Args:
            n: Number of beneficiaries to generate

        Returns:
            DataFrame with de-identified beneficiary features
        """
        logger.info(f"Generating {n} synthetic beneficiaries...")

        beneficiaries = []
        for i in range(n):
            # Age distribution based on healthcare utilization patterns
            age_bucket = np.random.choice(
                ["0-18", "19-35", "36-50", "51-65", "65+"],
                p=[0.15, 0.20, 0.25, 0.25, 0.15]
            )
            gender = np.random.choice(["M", "F"], p=[0.48, 0.52])

            # Claims pattern (most have few claims, some heavy users)
            total_claims = int(np.random.exponential(3)) + 1
            total_amount = total_claims * np.random.uniform(10000, 100000)

            beneficiary = {
                "beneficiary_id": f"BEN-{self._generate_id('', 12)}",
                "age_bucket": age_bucket,
                "gender": gender,
                "state_code": random.choice(self.STATE_CODES),
                "total_claims_12m": total_claims,
                "total_amount_12m": round(total_amount, 2),
                "unique_providers_12m": min(total_claims, np.random.poisson(1.5) + 1),
                "unique_procedures_12m": min(total_claims, np.random.poisson(2) + 1),
                "anomaly_score": None,  # Will be computed
                "repeat_admission_flag": total_claims > 5,
                "multi_provider_flag": np.random.random() < 0.1,
            }
            beneficiaries.append(beneficiary)

        df = pd.DataFrame(beneficiaries)
        logger.info(f"Generated {len(df)} beneficiaries")
        return df

    def generate_claims(
        self,
        n: int = 10000,
        providers_df: pd.DataFrame = None,
        beneficiaries_df: pd.DataFrame = None,
        fraud_rate: float = 0.03,
        start_date: date = None,
        end_date: date = None
    ) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        Generate synthetic claims with fraud labels.

        Args:
            n: Number of claims to generate
            providers_df: Provider DataFrame (generates if None)
            beneficiaries_df: Beneficiary DataFrame (generates if None)
            fraud_rate: Proportion of fraudulent claims (~3% realistic)
            start_date: Start date for claims
            end_date: End date for claims

        Returns:
            Tuple of (claims_df, labels_df)

        Fraud patterns injected:
        - Phantom claims
        - Upcoding (higher amounts)
        - Unusual procedure-diagnosis combinations
        - High-frequency providers
        """
        logger.info(f"Generating {n} synthetic claims with {fraud_rate*100:.1f}% fraud rate...")

        if providers_df is None:
            providers_df = self.generate_providers(n=max(100, n // 100))
        if beneficiaries_df is None:
            beneficiaries_df = self.generate_beneficiaries(n=max(500, n // 20))

        if start_date is None:
            start_date = date.today() - timedelta(days=365)
        if end_date is None:
            end_date = date.today()

        providers = providers_df["provider_id"].tolist()
        beneficiaries = beneficiaries_df["beneficiary_id"].tolist()

        # Determine which claims are fraudulent
        num_fraud = int(n * fraud_rate)
        fraud_indices = set(random.sample(range(n), num_fraud))

        # Some providers are "bad actors" (higher fraud concentration)
        bad_provider_indices = random.sample(range(len(providers)), max(1, len(providers) // 20))
        bad_providers = [providers[i] for i in bad_provider_indices]

        claims = []
        labels = []

        for i in range(n):
            is_fraud = i in fraud_indices

            # Fraud claims more likely from bad providers
            if is_fraud and random.random() < 0.6:
                provider_id = random.choice(bad_providers)
            else:
                provider_id = random.choice(providers)

            beneficiary_id = random.choice(beneficiaries)
            procedure_code = random.choice(self.PROCEDURE_CODES)
            icd_primary = random.choice(self.ICD_CODES)

            # Base amount depends on procedure
            base_amounts = {
                "P1": 50000,   # General
                "P2": 150000,  # Cardiac
                "P3": 100000,  # Orthopedic
                "P4": 200000,  # Oncology
                "P5": 30000,   # Maternity/Eye
            }
            base_amount = base_amounts.get(procedure_code[:2], 50000)
            claim_amount = base_amount * np.random.uniform(0.5, 1.5)

            # Fraud: inflate amounts
            if is_fraud and random.random() < 0.4:
                claim_amount *= np.random.uniform(1.5, 3.0)

            # Generate dates
            days_offset = random.randint(0, (end_date - start_date).days)
            submission_date = start_date + timedelta(days=days_offset)
            los = max(1, int(np.random.exponential(3)))  # Length of stay

            # Fraud: unusually short or long stays
            if is_fraud and random.random() < 0.3:
                los = 1 if random.random() < 0.5 else los * 3

            admission_date = submission_date - timedelta(days=los + random.randint(1, 3))
            discharge_date = admission_date + timedelta(days=los)

            claim = {
                "claim_id": f"CLM-{submission_date.year}-{i:06d}",
                "preauth_id": f"PA-{i:06d}" if random.random() > 0.2 else None,
                "provider_id": provider_id,
                "beneficiary_id": beneficiary_id,
                "icd_primary": icd_primary,
                "icd_secondary": random.sample(self.ICD_CODES, k=min(3, np.random.poisson(1))),
                "procedure_code": procedure_code,
                "package_code": f"PKG-{procedure_code}",
                "package_name": f"Package for {procedure_code}",
                "claim_amount": round(claim_amount, 2),
                "approved_amount": round(claim_amount * np.random.uniform(0.8, 1.0), 2) if not is_fraud else None,
                "deduction_amount": 0,
                "admission_date": admission_date,
                "discharge_date": discharge_date,
                "claim_submission_ts": datetime.combine(submission_date, datetime.min.time()),
                "claim_status": ClaimStatus.APPROVED.value if not is_fraud else ClaimStatus.UNDER_REVIEW.value,
                "attending_physician": f"DOC-{random.randint(10000, 99999)}",
            }
            claims.append(claim)

            label = {
                "claim_id": claim["claim_id"],
                "is_fraudulent": 1 if is_fraud else 0,
                "fraud_type": random.choice(list(FraudType)).value if is_fraud else None
            }
            labels.append(label)

        claims_df = pd.DataFrame(claims)
        labels_df = pd.DataFrame(labels)

        logger.info(f"Generated {len(claims_df)} claims, {labels_df['is_fraudulent'].sum()} fraudulent ({labels_df['is_fraudulent'].mean()*100:.2f}%)")

        return claims_df, labels_df

    def generate_audit_outcomes(
        self,
        providers_df: pd.DataFrame,
        n: int = 500
    ) -> pd.DataFrame:
        """
        Generate synthetic audit outcome data.

        Args:
            providers_df: Provider DataFrame
            n: Number of audit outcomes

        Returns:
            DataFrame with audit outcomes
        """
        logger.info(f"Generating {n} synthetic audit outcomes...")

        providers = providers_df["provider_id"].tolist()
        audits = []

        for i in range(n):
            provider_id = random.choice(providers)
            audit_type = np.random.choice(
                [AuditType.ROUTINE, AuditType.TRIGGERED, AuditType.RANDOM],
                p=[0.3, 0.5, 0.2]
            )

            # Outcome distribution
            outcome = np.random.choice(
                [AuditOutcomeType.FRAUD_CONFIRMED, AuditOutcomeType.PARTIAL_FRAUD,
                 AuditOutcomeType.CLEARED, AuditOutcomeType.INCONCLUSIVE],
                p=[0.15, 0.25, 0.50, 0.10]
            )

            start_date = date.today() - timedelta(days=random.randint(30, 730))
            end_date = start_date + timedelta(days=random.randint(7, 60))

            claims_reviewed = random.randint(10, 200)
            fraud_found = outcome in [AuditOutcomeType.FRAUD_CONFIRMED, AuditOutcomeType.PARTIAL_FRAUD]

            if fraud_found:
                claims_fraudulent = int(claims_reviewed * np.random.uniform(0.1, 0.5))
                fraud_amount = claims_fraudulent * np.random.uniform(20000, 100000)
                recovery_amount = fraud_amount * np.random.uniform(0.3, 0.8)
                fraud_types = random.sample(list(FraudType), k=random.randint(1, 3))
            else:
                claims_fraudulent = 0
                fraud_amount = 0
                recovery_amount = 0
                fraud_types = []

            audit = {
                "audit_id": f"AUD-{start_date.year}-{i:04d}",
                "provider_id": provider_id,
                "audit_type": audit_type.value,
                "audit_start_date": start_date,
                "audit_end_date": end_date,
                "outcome": outcome.value,
                "fraud_amount": round(fraud_amount, 2),
                "recovery_amount": round(recovery_amount, 2),
                "claims_reviewed": claims_reviewed,
                "claims_fraudulent": claims_fraudulent,
                "fraud_types": [ft.value for ft in fraud_types],
                "evidence_summary": f"Audit completed for {provider_id}" if fraud_found else None
            }
            audits.append(audit)

        df = pd.DataFrame(audits)
        logger.info(f"Generated {len(df)} audit outcomes, {(df['outcome'].isin(['FRAUD_CONFIRMED', 'PARTIAL_FRAUD'])).sum()} with fraud found")
        return df

    def generate_complete_dataset(
        self,
        num_providers: int = 1000,
        num_beneficiaries: int = 5000,
        num_claims: int = 50000,
        num_audits: int = 500,
        fraud_rate: float = 0.03
    ) -> Dict[str, pd.DataFrame]:
        """
        Generate a complete synthetic dataset.

        Args:
            num_providers: Number of providers
            num_beneficiaries: Number of beneficiaries
            num_claims: Number of claims
            num_audits: Number of audit outcomes
            fraud_rate: Fraud rate in claims

        Returns:
            Dictionary with all DataFrames
        """
        logger.info("=" * 60)
        logger.info("GENERATING COMPLETE SYNTHETIC DATASET")
        logger.info("=" * 60)

        providers_df = self.generate_providers(num_providers)
        beneficiaries_df = self.generate_beneficiaries(num_beneficiaries)
        claims_df, labels_df = self.generate_claims(
            num_claims,
            providers_df,
            beneficiaries_df,
            fraud_rate
        )
        audits_df = self.generate_audit_outcomes(providers_df, num_audits)

        logger.info("=" * 60)
        logger.info("DATASET GENERATION COMPLETE")
        logger.info(f"  Providers: {len(providers_df)}")
        logger.info(f"  Beneficiaries: {len(beneficiaries_df)}")
        logger.info(f"  Claims: {len(claims_df)}")
        logger.info(f"  Fraud labels: {labels_df['is_fraudulent'].sum()} ({labels_df['is_fraudulent'].mean()*100:.2f}%)")
        logger.info(f"  Audit outcomes: {len(audits_df)}")
        logger.info("=" * 60)

        return {
            "providers": providers_df,
            "beneficiaries": beneficiaries_df,
            "claims": claims_df,
            "labels": labels_df,
            "audits": audits_df
        }

    def save_dataset(self, dataset: Dict[str, pd.DataFrame], output_dir: str) -> None:
        """
        Save dataset to parquet files.

        Args:
            dataset: Dictionary of DataFrames
            output_dir: Output directory path
        """
        from pathlib import Path
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        for name, df in dataset.items():
            filepath = output_path / f"{name}.parquet"
            df.to_parquet(filepath, index=False)
            logger.info(f"Saved {name} to {filepath}")


# ============================================
# CLI Entry Point
# ============================================
if __name__ == "__main__":
    """Generate synthetic data from command line."""
    import argparse

    parser = argparse.ArgumentParser(description="Generate synthetic PM-JAY data")
    parser.add_argument("--providers", type=int, default=1000, help="Number of providers")
    parser.add_argument("--beneficiaries", type=int, default=5000, help="Number of beneficiaries")
    parser.add_argument("--claims", type=int, default=50000, help="Number of claims")
    parser.add_argument("--audits", type=int, default=500, help="Number of audit outcomes")
    parser.add_argument("--fraud-rate", type=float, default=0.03, help="Fraud rate")
    parser.add_argument("--output", type=str, default="data/synthetic", help="Output directory")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")

    args = parser.parse_args()

    generator = SyntheticDataGenerator(seed=args.seed)
    dataset = generator.generate_complete_dataset(
        num_providers=args.providers,
        num_beneficiaries=args.beneficiaries,
        num_claims=args.claims,
        num_audits=args.audits,
        fraud_rate=args.fraud_rate
    )
    generator.save_dataset(dataset, args.output)
