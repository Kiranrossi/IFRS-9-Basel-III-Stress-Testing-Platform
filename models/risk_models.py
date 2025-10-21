"""
Credit Risk ML Models
=====================
Implements PD (Probability of Default), LGD (Loss Given Default), and EAD (Exposure at Default) models
Uses ensemble methods (RandomForest, XGBoost) for industry-grade predictions
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import xgboost as xgb
import warnings
warnings.filterwarnings('ignore')

class CreditRiskModel:
    """
    Comprehensive credit risk modeling system
    
    Components:
    - PD Model: Probability of Default using XGBoost classification
    - LGD Model: Loss Given Default using Random Forest regression
    - Risk Scoring: Combined credit risk score (0-1000 scale)
    """
    
    def __init__(self):
        self.pd_model = None  # Probability of Default model
        self.lgd_model = None  # Loss Given Default model
        self.scaler = StandardScaler()
        self.feature_columns = None
        self.is_trained = False
        
    def train(self, portfolio_data):
        """
        Train PD and LGD models on portfolio data
        
        Args:
            portfolio_data: DataFrame with loan characteristics and outcomes
        """
        
        # Define feature columns (these are the inputs to our ML models)
        feature_cols = [
            'loan_amount', 'interest_rate', 'term_months', 
            'credit_score', 'debt_to_income', 'annual_income',
            'employment_length', 'loan_to_value'
        ]
        
        self.feature_columns = feature_cols
        
        # Prepare training data
        X = portfolio_data[feature_cols].fillna(portfolio_data[feature_cols].median())
        
        # Train PD Model (Binary Classification: Will the loan default?)
        # Generate synthetic default labels based on credit score and other factors
        default_probability = self._calculate_base_pd(portfolio_data)
        y_default = (np.random.random(len(portfolio_data)) < default_probability).astype(int)
        
        # XGBoost is industry standard for credit risk - handles non-linear relationships well
        self.pd_model = xgb.XGBClassifier(
            n_estimators=100,
            max_depth=6,
            learning_rate=0.1,
            subsample=0.8,
            colsample_bytree=0.8,
            random_state=42,
            eval_metric='logloss'
        )
        
        self.pd_model.fit(X, y_default)
        
        # Train LGD Model (Regression: How much will we lose if default occurs?)
        # LGD typically ranges from 0% (full recovery) to 100% (total loss)
        y_lgd = self._calculate_base_lgd(portfolio_data)
        
        self.lgd_model = RandomForestRegressor(
            n_estimators=100,
            max_depth=10,
            min_samples_split=10,
            random_state=42
        )
        
        self.lgd_model.fit(X, y_lgd)
        
        self.is_trained = True
        
    def predict_pd(self, portfolio_data):
        """
        Predict Probability of Default for each loan
        
        Returns:
            Array of PD values (0 to 1, where 1 = 100% chance of default)
        """
        if not self.is_trained:
            # If model not trained, return baseline PD
            return self._calculate_base_pd(portfolio_data)
        
        X = portfolio_data[self.feature_columns].fillna(
            portfolio_data[self.feature_columns].median()
        )
        
        # predict_proba returns [prob_no_default, prob_default]
        # We want the second column (probability of default)
        pd_predictions = self.pd_model.predict_proba(X)[:, 1]
        
        # Ensure PD is between 0.001 (0.1%) and 0.999 (99.9%)
        pd_predictions = np.clip(pd_predictions, 0.001, 0.999)
        
        return pd_predictions
    
    def predict_lgd(self, portfolio_data):
        """
        Predict Loss Given Default for each loan
        
        Returns:
            Array of LGD values (0 to 1, where 1 = 100% loss)
        """
        if not self.is_trained:
            return self._calculate_base_lgd(portfolio_data)
        
        X = portfolio_data[self.feature_columns].fillna(
            portfolio_data[self.feature_columns].median()
        )
        
        lgd_predictions = self.lgd_model.predict(X)
        
        # LGD must be between 0 and 1
        lgd_predictions = np.clip(lgd_predictions, 0.0, 1.0)
        
        return lgd_predictions
    
    def calculate_risk_score(self, portfolio_data):
        """
        Calculate comprehensive credit risk score (0-1000 scale)
        Combines PD, LGD, and other risk factors
        
        Higher score = Higher risk
        """
        pd = self.predict_pd(portfolio_data)
        lgd = self.predict_lgd(portfolio_data)
        
        # Expected Loss = PD × LGD × EAD (simplified here as PD × LGD)
        expected_loss = pd * lgd
        
        # Convert to 0-1000 scale for easier interpretation
        risk_score = expected_loss * 1000
        
        return risk_score
    
    def _calculate_base_pd(self, portfolio_data):
        """
        Calculate baseline PD using credit fundamentals
        This is used for initial predictions before ML training
        """
        
        # PD is primarily driven by credit score
        # Industry standard: 300-850 credit score range
        credit_score_norm = (portfolio_data['credit_score'] - 300) / (850 - 300)
        base_pd = 1 - credit_score_norm  # Lower credit score = higher PD
        
        # Adjust for debt-to-income ratio (higher DTI = higher risk)
        dti_factor = portfolio_data['debt_to_income'] / 100  # Normalize
        base_pd = base_pd * (1 + dti_factor * 0.5)
        
        # Adjust for loan-to-value ratio (higher LTV = higher risk)
        ltv_factor = portfolio_data['loan_to_value'] / 100
        base_pd = base_pd * (1 + ltv_factor * 0.3)
        
        # Clip to reasonable range
        base_pd = np.clip(base_pd, 0.001, 0.50)  # Max 50% PD
        
        return base_pd
    
    def _calculate_base_lgd(self, portfolio_data):
        """
        Calculate baseline LGD using collateral and loan characteristics
        """
        
        # LGD is influenced by collateral value (loan-to-value ratio)
        # Higher LTV = less collateral = higher LGD
        ltv_impact = portfolio_data['loan_to_value'] / 100
        
        # Base LGD for different loan types
        base_lgd = np.where(
            portfolio_data['loan_type'] == 'secured',
            0.25,  # Secured loans: 25% average loss (better recovery)
            0.45   # Unsecured loans: 45% average loss (worse recovery)
        )
        
        # Adjust based on LTV
        lgd = base_lgd * (0.7 + 0.6 * ltv_impact)
        
        # Clip to 0-1 range
        lgd = np.clip(lgd, 0.10, 0.90)
        
        return lgd
    
    def get_feature_importance(self):
        """
        Return feature importance for model interpretability
        Useful for explaining to stakeholders which factors drive default risk
        """
        if not self.is_trained:
            return None
        
        importance_df = pd.DataFrame({
            'Feature': self.feature_columns,
            'PD_Importance': self.pd_model.feature_importances_,
            'LGD_Importance': self.lgd_model.feature_importances_
        })
        
        importance_df = importance_df.sort_values('PD_Importance', ascending=False)
        
        return importance_df
    
    def calculate_expected_loss(self, portfolio_data):
        """
        Calculate Expected Loss (EL) for each loan
        
        Formula: EL = PD × LGD × EAD
        
        This is the key metric used in IFRS 9 for ECL provisions
        """
        pd = self.predict_pd(portfolio_data)
        lgd = self.predict_lgd(portfolio_data)
        ead = portfolio_data['exposure_amount'].values  # EAD = outstanding balance
        
        expected_loss = pd * lgd * ead
        
        return expected_loss
    
    def segment_portfolio(self, portfolio_data):
        """
        Segment portfolio into risk categories for management reporting
        
        Returns:
            DataFrame with risk segment classifications
        """
        risk_scores = self.calculate_risk_score(portfolio_data)
        
        segments = pd.cut(
            risk_scores,
            bins=[0, 200, 400, 600, 1000],
            labels=['Low Risk', 'Medium Risk', 'High Risk', 'Very High Risk']
        )
        
        portfolio_data['risk_segment'] = segments
        
        return portfolio_data


class PortfolioAnalyzer:
    """
    Portfolio-level analytics and concentration risk analysis
    """
    
    def __init__(self, portfolio_data):
        self.portfolio = portfolio_data
        
    def calculate_concentration_risk(self):
        """
        Measure concentration risk by industry, geography, borrower
        High concentration = higher systemic risk
        """
        
        # Industry concentration (Herfindahl-Hirschman Index)
        industry_exposure = self.portfolio.groupby('industry')['exposure_amount'].sum()
        total_exposure = industry_exposure.sum()
        industry_shares = (industry_exposure / total_exposure) ** 2
        hhi_industry = industry_shares.sum()
        
        # Geographic concentration
        geo_exposure = self.portfolio.groupby('region')['exposure_amount'].sum()
        geo_shares = (geo_exposure / total_exposure) ** 2
        hhi_geography = geo_shares.sum()
        
        return {
            'industry_hhi': hhi_industry,
            'geography_hhi': hhi_geography,
            'concentration_level': 'High' if hhi_industry > 0.25 else 'Moderate' if hhi_industry > 0.15 else 'Low'
        }
    
    def calculate_var(self, confidence_level=0.99):
        """
        Calculate Value at Risk (VaR) - maximum loss at given confidence level
        
        Args:
            confidence_level: Typically 95% or 99%
        
        Returns:
            VaR amount in dollars
        """
        
        # Calculate potential losses for each loan
        losses = self.portfolio['exposure_amount'] * self.portfolio['PD'] * self.portfolio['LGD']
        
        # VaR is the percentile of the loss distribution
        var = np.percentile(losses, confidence_level * 100)
        
        return var
    
    def generate_portfolio_summary(self):
        """
        Create comprehensive portfolio summary statistics
        """
        
        summary = {
            'total_loans': len(self.portfolio),
            'total_exposure': self.portfolio['exposure_amount'].sum(),
            'average_loan_size': self.portfolio['loan_amount'].mean(),
            'average_credit_score': self.portfolio['credit_score'].mean(),
            'average_pd': self.portfolio['PD'].mean() if 'PD' in self.portfolio.columns else None,
            'total_ecl': (self.portfolio['PD'] * self.portfolio['LGD'] * self.portfolio['exposure_amount']).sum() if 'PD' in self.portfolio.columns else None,
        }
        
        return summary