"""
Regulatory Compliance Calculators
==================================
Implements IFRS 9 (Expected Credit Loss) and Basel III (Capital Adequacy) calculations
Based on international banking standards
"""

import pandas as pd
import numpy as np

class IFRS9Calculator:
    """
    IFRS 9 Expected Credit Loss (ECL) Calculator
    
    IFRS 9 requires banks to classify loans into 3 stages:
    - Stage 1: Performing (12-month ECL)
    - Stage 2: Underperforming but not defaulted (Lifetime ECL)
    - Stage 3: Credit-impaired/Defaulted (Lifetime ECL)
    
    Key concept: Banks must provision for expected losses BEFORE they happen
    """
    
    def __init__(self):
        # Stage classification thresholds
        self.stage_2_pd_threshold = 0.05  # 5% PD triggers Stage 2
        self.stage_3_dpd_threshold = 90   # 90 days past due = Stage 3
        self.stage_3_pd_threshold = 0.20  # 20% PD = credit-impaired
        
    def classify_stages(self, portfolio_data):
        """
        Classify each loan into IFRS 9 stages
        
        Stage 1: Low risk, no significant increase in credit risk
        Stage 2: Significant increase in credit risk since origination
        Stage 3: Credit-impaired (defaulted)
        """
        
        stages = np.ones(len(portfolio_data))  # Default to Stage 1
        
        # Stage 2: Significant deterioration in credit quality
        # Triggers: PD > 5%, credit score drop > 50 points, or high risk segment
        stage_2_mask = (
            (portfolio_data['PD'] > self.stage_2_pd_threshold) |
            (portfolio_data['credit_score'] < 650) |
            (portfolio_data['days_past_due'] > 30)
        )
        stages[stage_2_mask] = 2
        
        # Stage 3: Default / Credit-impaired
        # Triggers: 90+ days past due, PD > 20%, or default flag
        stage_3_mask = (
            (portfolio_data['days_past_due'] >= self.stage_3_dpd_threshold) |
            (portfolio_data['PD'] > self.stage_3_pd_threshold) |
            (portfolio_data.get('default_flag', False) == True)
        )
        stages[stage_3_mask] = 3
        
        return stages
    
    def calculate_ecl(self, portfolio_data, stage):
        """
        Calculate Expected Credit Loss based on stage
        
        Stage 1: 12-month ECL = PD(12m) × LGD × EAD
        Stage 2 & 3: Lifetime ECL = PD(lifetime) × LGD × EAD
        """
        
        pd = portfolio_data['PD']
        lgd = portfolio_data['LGD']
        ead = portfolio_data['exposure_amount']
        
        if stage == 1:
            # 12-month ECL (proportional to loan term)
            term_factor = np.minimum(portfolio_data['term_months'] / 12, 1.0)
            ecl = pd * lgd * ead * term_factor
        else:
            # Lifetime ECL (full term)
            # For Stage 2/3, we assume higher PD over lifetime
            lifetime_pd_multiplier = 1.5 if stage == 2 else 2.0
            ecl = pd * lifetime_pd_multiplier * lgd * ead
        
        return ecl
    
    def calculate_impairment(self, portfolio_data):
        """
        Complete IFRS 9 impairment calculation
        
        Returns:
            Dictionary with stage-wise ECL provisions
        """
        
        # Ensure required columns exist
        if 'PD' not in portfolio_data.columns:
            raise ValueError("Portfolio must have PD predictions")
        
        # Classify stages
        portfolio_data['IFRS9_Stage'] = self.classify_stages(portfolio_data)
        
        # Calculate ECL for each stage
        results = {}
        
        for stage in [1, 2, 3]:
            stage_mask = portfolio_data['IFRS9_Stage'] == stage
            stage_loans = portfolio_data[stage_mask]
            
            if len(stage_loans) > 0:
                stage_ecl = self.calculate_ecl(stage_loans, stage)
                results[f'stage_{stage}_count'] = len(stage_loans)
                results[f'stage_{stage}_exposure'] = stage_loans['exposure_amount'].sum()
                results[f'stage_{stage}_ecl'] = stage_ecl.sum()
            else:
                results[f'stage_{stage}_count'] = 0
                results[f'stage_{stage}_exposure'] = 0
                results[f'stage_{stage}_ecl'] = 0
        
        # Total metrics
        results['total_ecl'] = sum([results[f'stage_{i}_ecl'] for i in [1, 2, 3]])
        results['total_exposure'] = portfolio_data['exposure_amount'].sum()
        results['ecl_coverage_ratio'] = results['total_ecl'] / results['total_exposure']
        
        # Add stage assignments to portfolio
        portfolio_data['ECL'] = 0.0
        for stage in [1, 2, 3]:
            stage_mask = portfolio_data['IFRS9_Stage'] == stage
            if stage_mask.any():
                portfolio_data.loc[stage_mask, 'ECL'] = self.calculate_ecl(
                    portfolio_data[stage_mask], stage
                )
        
        return results
    
    def calculate_stage_transitions(self, portfolio_current, portfolio_previous):
        """
        Track movement between stages (for quarterly reporting)
        
        Returns:
            Transition matrix showing flows between stages
        """
        
        current_stages = self.classify_stages(portfolio_current)
        previous_stages = self.classify_stages(portfolio_previous)
        
        transition_matrix = pd.crosstab(
            previous_stages, 
            current_stages,
            rownames=['Previous Stage'],
            colnames=['Current Stage']
        )
        
        return transition_matrix


class BaselIIICalculator:
    """
    Basel III Capital Adequacy Calculator
    
    Basel III requires banks to maintain minimum capital ratios:
    - CET1 (Common Equity Tier 1): 4.5% minimum
    - Tier 1 Capital: 6.0% minimum
    - Total Capital: 8.0% minimum
    
    Key concept: Banks must have enough high-quality capital to absorb losses
    """
    
    def __init__(self):
        # Risk weight mappings (simplified Basel III approach)
        self.risk_weights = {
            'corporate': 0.75,    # 75% risk weight
            'retail': 0.75,       # 75% risk weight
            'mortgage': 0.35,     # 35% risk weight (secured by property)
            'sovereign': 0.00,    # 0% risk weight (government bonds)
            'sme': 0.85          # 85% risk weight (small business)
        }
        
        # Capital requirements
        self.cet1_minimum = 0.045  # 4.5%
        self.tier1_minimum = 0.060  # 6.0%
        self.total_capital_minimum = 0.080  # 8.0%
        
    def calculate_rwa(self, portfolio_data):
        """
        Calculate Risk Weighted Assets (RWA)
        
        RWA = Exposure × Risk Weight × Credit Risk Adjustment
        
        Credit risk adjustment accounts for PD/LGD
        """
        
        # Base risk weight by loan type
        portfolio_data['base_risk_weight'] = portfolio_data['loan_type'].map(
            lambda x: self.risk_weights.get(x, 0.75)
        )
        
        # Adjust risk weight based on credit quality (PD/LGD)
        # Higher PD/LGD = higher risk weight
        pd_adjustment = 1 + (portfolio_data['PD'] * 2)  # Max 3x multiplier
        lgd_adjustment = 0.5 + (portfolio_data['LGD'] * 0.5)  # 0.5 to 1.0x
        
        # Final RWA calculation
        credit_risk_multiplier = pd_adjustment * lgd_adjustment
        rwa = (
            portfolio_data['exposure_amount'] * 
            portfolio_data['base_risk_weight'] * 
            credit_risk_multiplier
        )
        
        portfolio_data['RWA'] = rwa
        
        return rwa
    
    def calculate_capital_ratios(self, portfolio_data, capital_amounts=None):
        """
        Calculate Basel III capital ratios
        
        Args:
            portfolio_data: Loan portfolio with PD/LGD
            capital_amounts: Dict with CET1, AT1, Tier2 capital (if None, uses defaults)
        
        Returns:
            Dict with capital ratios and compliance status
        """
        
        # Calculate total RWA
        total_rwa = self.calculate_rwa(portfolio_data).sum()
        
        # If capital amounts not provided, simulate based on portfolio size
        if capital_amounts is None:
            total_exposure = portfolio_data['exposure_amount'].sum()
            # Typical bank capital structure (as % of total exposure)
            capital_amounts = {
                'cet1': total_exposure * 0.12,  # 12% of exposure
                'at1': total_exposure * 0.02,   # 2% (Additional Tier 1)
                'tier2': total_exposure * 0.03  # 3% (Tier 2)
            }
        
        # Calculate ratios
        cet1_ratio = capital_amounts['cet1'] / total_rwa
        tier1_capital = capital_amounts['cet1'] + capital_amounts.get('at1', 0)
        tier1_ratio = tier1_capital / total_rwa
        total_capital = tier1_capital + capital_amounts.get('tier2', 0)
        total_capital_ratio = total_capital / total_rwa
        
        # Check compliance
        results = {
            'total_rwa': total_rwa,
            'cet1_capital': capital_amounts['cet1'],
            'tier1_capital': tier1_capital,
            'total_capital': total_capital,
            'cet1_ratio': cet1_ratio,
            'tier1_ratio': tier1_ratio,
            'total_capital_ratio': total_capital_ratio,
            'cet1_compliant': cet1_ratio >= self.cet1_minimum,
            'tier1_compliant': tier1_ratio >= self.tier1_minimum,
            'total_capital_compliant': total_capital_ratio >= self.total_capital_minimum,
            'capital_buffer': cet1_ratio - self.cet1_minimum
        }
        
        return results
    
    def calculate_leverage_ratio(self, total_exposure, tier1_capital):
        """
        Basel III Leverage Ratio = Tier 1 Capital / Total Exposure
        Minimum: 3%
        
        This is a non-risk-based backstop to prevent excessive leverage
        """
        
        leverage_ratio = tier1_capital / total_exposure
        
        return {
            'leverage_ratio': leverage_ratio,
            'leverage_compliant': leverage_ratio >= 0.03,
            'leverage_minimum': 0.03
        }
    
    def calculate_lcr(self, liquid_assets, net_cash_outflows):
        """
        Liquidity Coverage Ratio (LCR)
        
        LCR = High Quality Liquid Assets / Net Cash Outflows (30 days)
        Minimum: 100%
        
        Ensures bank has enough liquid assets to survive 30-day stress
        """
        
        lcr = liquid_assets / net_cash_outflows
        
        return {
            'lcr': lcr,
            'lcr_compliant': lcr >= 1.0,
            'lcr_minimum': 1.0
        }


class StressTestEngine:
    """
    Stress Testing Framework
    
    Applies macroeconomic shocks to portfolio and recalculates risk metrics
    """
    
    def __init__(self):
        pass
    
    def apply_stress_scenario(self, portfolio_data, scenario_params):
        """
        Apply stress scenario to portfolio
        
        Args:
            portfolio_data: Base case portfolio
            scenario_params: Dict with stress parameters (PD/LGD multipliers, etc.)
        
        Returns:
            Stressed portfolio with adjusted risk parameters
        """
        
        stressed_portfolio = portfolio_data.copy()
        
        # Apply PD shock (economic downturn increases defaults)
        stressed_portfolio['PD'] = (
            portfolio_data['PD'] * scenario_params.get('pd_multiplier', 1.0)
        )
        stressed_portfolio['PD'] = np.clip(stressed_portfolio['PD'], 0, 0.99)
        
        # Apply LGD shock (market downturn reduces collateral values)
        stressed_portfolio['LGD'] = (
            portfolio_data['LGD'] * scenario_params.get('lgd_multiplier', 1.0)
        )
        stressed_portfolio['LGD'] = np.clip(stressed_portfolio['LGD'], 0, 1.0)
        
        # Apply exposure shock (credit line drawdowns during stress)
        if 'ead_multiplier' in scenario_params:
            stressed_portfolio['exposure_amount'] = (
                portfolio_data['exposure_amount'] * scenario_params['ead_multiplier']
            )
        
        return stressed_portfolio
    
    def run_stress_test(self, portfolio_data, scenarios):
        """
        Run multiple stress scenarios
        
        Returns:
            DataFrame comparing metrics across scenarios
        """
        
        results = []
        
        for scenario_name, scenario_params in scenarios.items():
            stressed_portfolio = self.apply_stress_scenario(portfolio_data, scenario_params)
            
            # Calculate stressed metrics
            ifrs9_calc = IFRS9Calculator()
            ifrs9_results = ifrs9_calc.calculate_impairment(stressed_portfolio)
            
            basel_calc = BaselIIICalculator()
            basel_results = basel_calc.calculate_capital_ratios(stressed_portfolio)
            
            results.append({
                'scenario': scenario_name,
                'total_ecl': ifrs9_results['total_ecl'],
                'stage_3_count': ifrs9_results['stage_3_count'],
                'cet1_ratio': basel_results['cet1_ratio'],
                'capital_compliant': basel_results['cet1_compliant']
            })
        
        return pd.DataFrame(results)