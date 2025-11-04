"""
Configuration Settings
======================
Central configuration for the application
"""

# Application Settings
APP_CONFIG = {
    'app_name': 'IFRS 9 & Basel III Stress Testing Platform',
    'version': '1.0.0',
    'author': 'MSc Data Science Candidate',
    'organization': 'Auronova Consulting Demo'
}

# Stress Test Scenarios
STRESS_SCENARIOS = {
    'Baseline': {
        'description': 'Normal economic conditions',
        'gdp_shock': 0.025,  # 2.5% GDP growth
        'unemployment_change': 0.0,
        'pd_multiplier': 1.0,
        'lgd_multiplier': 1.0,
        'ead_multiplier': 1.0
    },
    'Adverse': {
        'description': 'Moderate economic downturn',
        'gdp_shock': -0.015,  # -1.5% GDP
        'unemployment_change': 0.025,  # +2.5% unemployment
        'pd_multiplier': 1.8,  # 80% increase in defaults
        'lgd_multiplier': 1.15,  # 15% increase in loss severity
        'ead_multiplier': 1.1  # 10% increase in exposures (credit line drawdowns)
    },
    'Severe': {
        'description': 'Severe recession scenario',
        'gdp_shock': -0.045,  # -4.5% GDP
        'unemployment_change': 0.055,  # +5.5% unemployment
        'pd_multiplier': 3.0,  # 200% increase in defaults
        'lgd_multiplier': 1.35,  # 35% increase in loss severity
        'ead_multiplier': 1.25  # 25% increase in exposures
    }
}

# IFRS 9 Configuration
IFRS9_CONFIG = {
    'stage_2_pd_threshold': 0.05,  # 5% PD triggers Stage 2
    'stage_3_dpd_threshold': 90,  # 90 days past due = Stage 3
    'stage_3_pd_threshold': 0.20,  # 20% PD = credit-impaired
    'sicr_pd_multiplier': 2.0,  # 100% increase in PD = SICR
    'stage_2_dpd_threshold': 30  # 30 DPD backstop for Stage 2
}

# Basel III Configuration
BASEL3_CONFIG = {
    'cet1_minimum': 0.045,  # 4.5%
    'tier1_minimum': 0.060,  # 6.0%
    'total_capital_minimum': 0.080,  # 8.0%
    'capital_conservation_buffer': 0.025,  # 2.5%
    'leverage_ratio_minimum': 0.03,  # 3%
    'lcr_minimum': 1.0  # 100%
}

# Risk Weights (simplified Basel standardized approach)
RISK_WEIGHTS = {
    'sovereign': 0.00,
    'bank': 0.20,
    'mortgage': 0.35,
    'corporate': 0.75,
    'retail': 0.75,
    'sme': 0.85,
    'equity': 1.00
}

# Model Parameters
MODEL_CONFIG = {
    'random_state': 42,
    'test_size': 0.2,
    'cv_folds': 5,
    'n_estimators': 100
}

# Data Generation Parameters
DATA_CONFIG = {
    'industries': [
        'Technology', 'Healthcare', 'Financial Services', 'Manufacturing',
        'Retail', 'Real Estate', 'Energy', 'Transportation', 'Telecommunications',
        'Consumer Goods'
    ],
    'regions': [
        'North America', 'Europe', 'Asia Pacific', 'Latin America',
        'Middle East', 'Africa'
    ],
    'loan_types': ['corporate', 'retail', 'mortgage', 'sme'],
    'credit_score_range': (300, 850),
    'loan_amount_range': (10000, 5000000),
    'interest_rate_range': (0.02, 0.15),
    'term_range': (12, 120)
}

# Color Schemes
COLOR_SCHEMES = {
    'stage_colors': {
        1: '#10b981',  # Green
        2: '#f59e0b',  # Orange
        3: '#ef4444'   # Red
    },
    'risk_colors': {
        'low': '#10b981',
        'medium': '#3b82f6',
        'high': '#f59e0b',
        'very_high': '#ef4444'
    },
    'primary': '#1e3a8a',
    'secondary': '#3b82f6',
    'success': '#10b981',
    'warning': '#f59e0b',
    'danger': '#ef4444'
}