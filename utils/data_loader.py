"""
FIXED Data Loader with Smart Column Mapping
============================================
Handles CSV uploads with automatic column name standardization
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from utils.config import DATA_CONFIG

def standardize_portfolio_columns(df):
    """
    Standardize column names from uploaded CSV
    
    Handles common variations like:
    - pd_12m → PD
    - lgd → LGD  
    - exposure_amount / loan_amount
    - ifrs9_stage / stage
    """
    
    # Create column mapping dictionary
    column_mapping = {
        # PD variations
        'pd_12m': 'PD',
        'pd': 'PD',
        'probability_of_default': 'PD',
        'default_probability': 'PD',
        
        # LGD variations  
        'lgd': 'LGD',
        'loss_given_default': 'LGD',
        'lgd_rate': 'LGD',
        
        # Exposure variations
        'exposure_amount': 'exposure_amount',
        'loan_amount': 'loan_amount',
        'outstanding_balance': 'exposure_amount',
        'balance': 'exposure_amount',
        
        # ECL variations
        'ecl_provision': 'ECL',
        'ecl': 'ECL',
        'provision': 'ECL',
        'expected_credit_loss': 'ECL',
        
        # Stage variations
        'ifrs9_stage': 'IFRS9_Stage',
        'stage': 'IFRS9_Stage',
        'impairment_stage': 'IFRS9_Stage',
        
        # Risk score
        'risk_score': 'Risk_Score',
        'credit_risk_score': 'Risk_Score',
        'score': 'Risk_Score',
    }
    
    # Convert all column names to lowercase for matching
    df.columns = df.columns.str.lower().str.strip()
    
    # Apply mapping
    df = df.rename(columns=column_mapping)
    
    # Ensure exposure_amount exists
    if 'exposure_amount' not in df.columns and 'loan_amount' in df.columns:
        df['exposure_amount'] = df['loan_amount']
    
    # Handle IFRS9_Stage format (convert string to numeric)
    if 'IFRS9_Stage' in df.columns:
        if df['IFRS9_Stage'].dtype == 'object':
            stage_map = {
                'Stage 1': 1, 'stage 1': 1, 'S1': 1, '1': 1,
                'Stage 2': 2, 'stage 2': 2, 'S2': 2, '2': 2,
                'Stage 3': 3, 'stage 3': 3, 'S3': 3, '3': 3
            }
            df['IFRS9_Stage'] = df['IFRS9_Stage'].map(stage_map)
    
    # Calculate missing required fields
    if 'PD' not in df.columns and 'credit_score' in df.columns:
        # Estimate PD from credit score
        df['PD'] = calculate_pd_from_credit_score(df['credit_score'])
    
    if 'LGD' not in df.columns:
        # Default LGD based on loan type or use conservative estimate
        if 'loan_type' in df.columns:
            lgd_defaults = {'corporate': 0.45, 'retail': 0.50, 'mortgage': 0.25, 'sme': 0.50}
            df['LGD'] = df['loan_type'].map(lgd_defaults).fillna(0.45)
        else:
            df['LGD'] = 0.45  # Conservative default
    
    if 'ECL' not in df.columns and 'PD' in df.columns and 'LGD' in df.columns:
        # Calculate ECL
        df['ECL'] = df['PD'] * df['LGD'] * df['exposure_amount']
    
    if 'Risk_Score' not in df.columns and 'PD' in df.columns and 'LGD' in df.columns:
        # Calculate risk score
        df['Risk_Score'] = df['PD'] * df['LGD'] * 1000
    
    if 'IFRS9_Stage' not in df.columns and 'PD' in df.columns:
        # Classify stages based on PD
        df['IFRS9_Stage'] = classify_ifrs9_stages(df)
    
    # Ensure required columns exist with defaults
    required_defaults = {
        'days_past_due': 0,
        'default_flag': 0,
        'term_months': 60,
        'interest_rate': 0.06,
        'debt_to_income': 35.0,
        'employment_length': 5.0,
        'loan_to_value': 75.0,
        'annual_income': 75000.0
    }
    
    for col, default_val in required_defaults.items():
        if col not in df.columns:
            df[col] = default_val
    
    return df


def calculate_pd_from_credit_score(credit_scores):
    """
    Estimate PD from credit score using industry standard mapping
    
    Credit Score → PD relationship:
    - 750+: 0.5-2% PD (Excellent)
    - 700-749: 2-5% PD (Good)
    - 650-699: 5-10% PD (Fair)
    - 600-649: 10-20% PD (Poor)
    - <600: 20%+ PD (Very Poor)
    """
    
    credit_score_norm = (credit_scores - 300) / (850 - 300)
    base_pd = 1 - credit_score_norm
    
    # Apply sigmoid transformation for realistic PD curve
    pd = 1 / (1 + np.exp(-10 * (base_pd - 0.5)))
    
    # Clip to reasonable range
    pd = np.clip(pd, 0.001, 0.50)
    
    return pd


def classify_ifrs9_stages(df):
    """
    Classify loans into IFRS 9 stages based on PD and other factors
    
    Stage 1: Low risk, PD < 5%
    Stage 2: SICR, PD 5-20%
    Stage 3: Default, PD > 20% or 90+ DPD
    """
    
    stages = np.ones(len(df))  # Default to Stage 1
    
    # Stage 2: Significant increase in credit risk
    stage_2_mask = (
        (df['PD'] >= 0.05) & (df['PD'] < 0.20) |
        (df.get('days_past_due', 0) > 30) & (df.get('days_past_due', 0) < 90)
    )
    stages[stage_2_mask] = 2
    
    # Stage 3: Credit-impaired / Default
    stage_3_mask = (
        (df['PD'] >= 0.20) |
        (df.get('days_past_due', 0) >= 90) |
        (df.get('default_flag', 0) == 1)
    )
    stages[stage_3_mask] = 3
    
    return stages.astype(int)


def load_portfolio_data(file_path):
    """
    Load portfolio data from CSV file with smart column mapping
    
    Args:
        file_path: Path to CSV file or uploaded file object
    
    Returns:
        Standardized DataFrame with portfolio data
    """
    
    try:
        # Read CSV
        if isinstance(file_path, str):
            portfolio = pd.read_csv(file_path)
        else:
            portfolio = pd.read_csv(file_path)
        
        # Standardize columns
        portfolio = standardize_portfolio_columns(portfolio)
        
        # Validate required columns
        required_columns = ['loan_id', 'exposure_amount', 'credit_score']
        missing_columns = [col for col in required_columns if col not in portfolio.columns]
        
        if missing_columns:
            raise ValueError(f"Missing required columns: {missing_columns}")
        
        # Add calculated fields
        portfolio = add_calculated_fields(portfolio)
        
        return portfolio
    
    except Exception as e:
        raise Exception(f"Error loading portfolio data: {str(e)}")


def generate_synthetic_portfolio(n_loans=1000, seed=42):
    """
    Generate synthetic loan portfolio with realistic characteristics
    
    Args:
        n_loans: Number of loans to generate
        seed: Random seed for reproducibility
    
    Returns:
        DataFrame with synthetic loan portfolio
    """
    
    np.random.seed(seed)
    
    # Generate loan IDs
    loan_ids = [f'LOAN_{i:06d}' for i in range(1, n_loans + 1)]
    
    # Generate loan types
    loan_types = np.random.choice(
        DATA_CONFIG['loan_types'],
        size=n_loans,
        p=[0.35, 0.30, 0.20, 0.15]  # Corporate, Retail, Mortgage, SME
    )
    
    # Generate industries
    industries = np.random.choice(
        DATA_CONFIG['industries'],
        size=n_loans
    )
    
    # Generate regions
    regions = np.random.choice(
        DATA_CONFIG['regions'],
        size=n_loans,
        p=[0.30, 0.25, 0.25, 0.10, 0.05, 0.05]
    )
    
    # Generate credit scores (higher for secured loans)
    credit_scores = np.zeros(n_loans)
    for i, lt in enumerate(loan_types):
        if lt == 'mortgage':
            credit_scores[i] = np.random.normal(720, 50)
        elif lt == 'corporate':
            credit_scores[i] = np.random.normal(680, 60)
        elif lt == 'retail':
            credit_scores[i] = np.random.normal(650, 70)
        else:  # SME
            credit_scores[i] = np.random.normal(640, 65)
    
    credit_scores = np.clip(credit_scores, 300, 850)
    
    # Generate loan amounts (larger for corporate/mortgage)
    loan_amounts = np.zeros(n_loans)
    for i, lt in enumerate(loan_types):
        if lt == 'corporate':
            loan_amounts[i] = np.random.lognormal(13, 1.2)
        elif lt == 'mortgage':
            loan_amounts[i] = np.random.lognormal(12.5, 0.8)
        elif lt == 'retail':
            loan_amounts[i] = np.random.lognormal(10, 1.0)
        else:  # SME
            loan_amounts[i] = np.random.lognormal(11.5, 1.1)
    
    loan_amounts = np.clip(loan_amounts, 10000, 5000000)
    
    # Generate interest rates
    base_rates = {'mortgage': 0.045, 'corporate': 0.055, 'retail': 0.085, 'sme': 0.075}
    
    interest_rates = np.array([
        base_rates[lt] + np.random.normal(0, 0.015) + ((850 - cs) / 850) * 0.05
        for lt, cs in zip(loan_types, credit_scores)
    ])
    interest_rates = np.clip(interest_rates, 0.02, 0.18)
    
    # Generate loan terms
    term_months = np.zeros(n_loans, dtype=int)
    for i, lt in enumerate(loan_types):
        if lt == 'mortgage':
            term_months[i] = np.random.choice([180, 240, 360])
        elif lt == 'corporate':
            term_months[i] = np.random.choice([36, 60, 84, 120])
        elif lt == 'retail':
            term_months[i] = np.random.choice([12, 24, 36, 48, 60])
        else:
            term_months[i] = np.random.choice([24, 36, 60, 84])
    
    # Generate origination dates
    end_date = datetime.now()
    start_date = end_date - timedelta(days=365*3)
    
    origination_dates = [
        start_date + timedelta(days=np.random.randint(0, 1095))
        for _ in range(n_loans)
    ]
    
    months_since_orig = [(end_date - od).days // 30 for od in origination_dates]
    
    # Generate other fields
    dti_ratios = np.random.beta(2, 5, n_loans) * 60 + 15
    annual_incomes = loan_amounts * np.random.uniform(3, 8, n_loans)
    employment_lengths = np.clip(np.random.exponential(5, n_loans), 0, 40)
    
    ltv_ratios = np.zeros(n_loans)
    for i, lt in enumerate(loan_types):
        if lt in ['mortgage', 'corporate']:
            ltv_ratios[i] = np.random.beta(4, 2) * 50 + 40
        else:
            ltv_ratios[i] = np.random.uniform(60, 95)
    
    dpd = np.random.choice(
        [0, 0, 0, 0, 0, 15, 30, 45, 60, 90, 120],
        size=n_loans,
        p=[0.70, 0.10, 0.05, 0.03, 0.02, 0.03, 0.03, 0.02, 0.01, 0.005, 0.005]
    )
    
    # Calculate exposure
    months_remaining = term_months - months_since_orig
    repayment_fraction = np.maximum(months_remaining / term_months, 0.5)
    exposure_amounts = loan_amounts * repayment_fraction
    
    # Calculate PD and LGD
    pd_values = calculate_pd_from_credit_score(credit_scores)
    
    lgd_values = np.zeros(n_loans)
    for i, lt in enumerate(loan_types):
        if lt == 'mortgage':
            lgd_values[i] = np.random.beta(2, 5) * 0.30 + 0.10
        elif lt == 'corporate':
            lgd_values[i] = np.random.beta(3, 4) * 0.40 + 0.30
        else:
            lgd_values[i] = np.random.beta(4, 3) * 0.50 + 0.30
    
    lgd_values = np.clip(lgd_values, 0.10, 0.90)
    
    # Calculate ECL and stages
    ecl_values = pd_values * lgd_values * exposure_amounts
    
    # Create DataFrame
    portfolio = pd.DataFrame({
        'loan_id': loan_ids,
        'loan_type': loan_types,
        'industry': industries,
        'region': regions,
        'credit_score': credit_scores.round(0).astype(int),
        'loan_amount': loan_amounts.round(2),
        'exposure_amount': exposure_amounts.round(2),
        'interest_rate': interest_rates.round(4),
        'term_months': term_months,
        'origination_date': origination_dates,
        'months_since_origination': months_since_orig,
        'debt_to_income': dti_ratios.round(2),
        'annual_income': annual_incomes.round(2),
        'employment_length': employment_lengths.round(1),
        'loan_to_value': ltv_ratios.round(2),
        'days_past_due': dpd,
        'default_flag': (dpd >= 90).astype(int),
        'PD': pd_values.round(6),
        'LGD': lgd_values.round(4),
        'ECL': ecl_values.round(2),
    })
    
    # Add IFRS9 stages
    portfolio['IFRS9_Stage'] = classify_ifrs9_stages(portfolio)
    
    # Add risk score
    portfolio['Risk_Score'] = (portfolio['PD'] * portfolio['LGD'] * 1000).round(2)
    
    return portfolio


def add_calculated_fields(portfolio):
    """Add calculated fields to portfolio for analysis"""
    
    # Calculate utilization rate
    if 'credit_limit' in portfolio.columns:
        portfolio['utilization_rate'] = portfolio['exposure_amount'] / portfolio['credit_limit']
    
    # Calculate vintage year
    if 'origination_date' in portfolio.columns:
        portfolio['vintage_year'] = pd.to_datetime(portfolio['origination_date']).dt.year
    
    # Calculate maturity date
    if 'origination_date' in portfolio.columns and 'term_months' in portfolio.columns:
        portfolio['maturity_date'] = (
            pd.to_datetime(portfolio['origination_date']) + 
            pd.to_timedelta(portfolio['term_months'] * 30, unit='D')
        )
    
    # Calculate remaining term
    if 'maturity_date' in portfolio.columns:
        portfolio['remaining_months'] = (
            (portfolio['maturity_date'] - pd.Timestamp.now()).dt.days / 30
        ).clip(lower=0)
    
    return portfolio


def validate_portfolio_data(portfolio):
    """
    Validate portfolio data for completeness and correctness
    
    Returns:
        Dict with validation results
    """
    
    validation_results = {
        'valid': True,
        'errors': [],
        'warnings': []
    }
    
    # Check for missing values in critical columns
    missing_counts = portfolio.isnull().sum()
    critical_columns = ['loan_id', 'loan_amount', 'exposure_amount', 'credit_score']
    
    for col in critical_columns:
        if col in portfolio.columns and missing_counts[col] > 0:
            validation_results['errors'].append(
                f"Critical column '{col}' has {missing_counts[col]} missing values"
            )
            validation_results['valid'] = False
    
    # Check for negative values
    numeric_columns = portfolio.select_dtypes(include=[np.number]).columns
    for col in numeric_columns:
        if col in portfolio.columns and (portfolio[col] < 0).any():
            validation_results['warnings'].append(
                f"Column '{col}' contains negative values"
            )
    
    # Check credit score range
    if 'credit_score' in portfolio.columns:
        if portfolio['credit_score'].min() < 300 or portfolio['credit_score'].max() > 850:
            validation_results['warnings'].append(
                "Credit scores outside typical range (300-850)"
            )
    
    # Check exposure vs loan amount
    if 'exposure_amount' in portfolio.columns and 'loan_amount' in portfolio.columns:
        if (portfolio['exposure_amount'] > portfolio['loan_amount'] * 1.1).any():
            validation_results['warnings'].append(
                "Some exposures significantly exceed original loan amounts"
            )
    
    # Check for duplicate loan IDs
    if 'loan_id' in portfolio.columns:
        if portfolio['loan_id'].duplicated().any():
            validation_results['errors'].append(
                f"Found {portfolio['loan_id'].duplicated().sum()} duplicate loan IDs"
            )
            validation_results['valid'] = False
    
    return validation_results


def save_portfolio_data(portfolio, file_path):
    """Save portfolio data to CSV file"""
    portfolio.to_csv(file_path, index=False)
    print(f"Portfolio data saved to {file_path}")


def get_portfolio_summary(portfolio):
    """Generate summary statistics for portfolio"""
    
    summary = {
        'total_loans': len(portfolio),
        'total_loan_amount': portfolio['loan_amount'].sum(),
        'total_exposure': portfolio['exposure_amount'].sum(),
        'average_loan_size': portfolio['loan_amount'].mean(),
        'median_credit_score': portfolio['credit_score'].median(),
        'average_interest_rate': portfolio['interest_rate'].mean(),
        'default_rate': (portfolio['default_flag'].sum() / len(portfolio) * 100) if 'default_flag' in portfolio.columns else None,
        'average_pd': portfolio['PD'].mean() if 'PD' in portfolio.columns else None,
        'total_ecl': portfolio['ECL'].sum() if 'ECL' in portfolio.columns else None
    }
    
    # Loan type distribution
    if 'loan_type' in portfolio.columns:
        summary['loan_type_distribution'] = portfolio['loan_type'].value_counts().to_dict()
    
    # IFRS9 stage distribution
    if 'IFRS9_Stage' in portfolio.columns:
        summary['stage_distribution'] = portfolio['IFRS9_Stage'].value_counts().to_dict()
    
    return summary