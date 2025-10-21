"""
Executive Dashboard Component
==============================
High-level KPIs and metrics for senior management
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

def create_executive_dashboard(portfolio, ifrs9_results, basel_results, scenario):
    """Create executive dashboard with key risk metrics"""
    
    st.markdown("### 📊 Key Performance Indicators")
    
    # CRITICAL FIX: Standardize column names
    # Map from CSV names to expected names
    if 'pd_12m' in portfolio.columns and 'PD' not in portfolio.columns:
        portfolio['PD'] = portfolio['pd_12m']
    if 'lgd' in portfolio.columns and 'LGD' not in portfolio.columns:
        portfolio['LGD'] = portfolio['lgd']
    if 'exposure_amount' not in portfolio.columns and 'loan_amount' in portfolio.columns:
        portfolio['exposure_amount'] = portfolio['loan_amount']
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Portfolio Size",
            f"${portfolio['exposure_amount'].sum()/1e6:.1f}M",
            help="Total outstanding exposure"
        )
        st.metric(
            "Number of Loans",
            f"{len(portfolio):,}",
            help="Total loan count"
        )
    
    with col2:
        avg_pd = portfolio['PD'].mean()
        st.metric(
            "Average PD",
            f"{avg_pd:.2%}",
            help="Average Probability of Default"
        )
        st.metric(
            "Average LGD",
            f"{portfolio['LGD'].mean():.2%}",
            help="Average Loss Given Default"
        )
    with col3:
        st.metric(
            "Total ECL Provision",
            f"${ifrs9_results['total_ecl']/1e6:.2f}M",
            delta=f"-${ifrs9_results['total_ecl']*0.08/1e6:.2f}M",
            delta_color="inverse",
            help="IFRS 9 Expected Credit Loss"
        )
        st.metric(
            "ECL Coverage",
            f"{ifrs9_results['ecl_coverage_ratio']:.2%}",
            help="ECL / Total Exposure"
        )
    
    with col4:
        cet1_ratio = basel_results['cet1_ratio']
        cet1_delta = cet1_ratio - 0.045
        st.metric(
            "CET1 Ratio",
            f"{cet1_ratio:.2%}",
            delta=f"+{cet1_delta:.2%} vs minimum",
            delta_color="normal" if cet1_ratio >= 0.045 else "inverse",
            help="Basel III Common Equity Tier 1"
        )
        
        status_icon = "🟢" if basel_results['cet1_compliant'] else "🔴"
        status_text = "Compliant" if basel_results['cet1_compliant'] else "Non-Compliant"
        st.markdown(f"**{status_icon} {status_text}**")
    
    st.markdown("---")
    
    # IFRS 9 Stage Distribution
    st.markdown("### 📈 IFRS 9 Stage Distribution")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Create stage distribution chart
        stage_data = pd.DataFrame({
            'Stage': ['Stage 1\n(Performing)', 'Stage 2\n(Underperforming)', 'Stage 3\n(Defaulted)'],
            'Count': [
                ifrs9_results['stage_1_count'],
                ifrs9_results['stage_2_count'],
                ifrs9_results['stage_3_count']
            ],
            'Exposure': [
                ifrs9_results['stage_1_exposure'],
                ifrs9_results['stage_2_exposure'],
                ifrs9_results['stage_3_exposure']
            ],
            'ECL': [
                ifrs9_results['stage_1_ecl'],
                ifrs9_results['stage_2_ecl'],
                ifrs9_results['stage_3_ecl']
            ]
        })
        
        fig = go.Figure()
        
        fig.add_trace(go.Bar(
            name='Loan Count',
            x=stage_data['Stage'],
            y=stage_data['Count'],
            marker_color=['#10b981', '#f59e0b', '#ef4444'],
            text=stage_data['Count'],
            textposition='outside'
        ))
        
        fig.update_layout(
            title='Loan Distribution by Stage',
            yaxis_title='Number of Loans',
            height=350,
            showlegend=False
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Stage metrics
        st.markdown("#### Stage Breakdown")
        
        for i, stage in enumerate(['Stage 1', 'Stage 2', 'Stage 3'], 1):
            count = ifrs9_results[f'stage_{i}_count']
            exposure = ifrs9_results[f'stage_{i}_exposure']
            ecl = ifrs9_results[f'stage_{i}_ecl']
            
            pct = (count / len(portfolio)) * 100 if len(portfolio) > 0 else 0
            
            color = '#10b981' if i == 1 else '#f59e0b' if i == 2 else '#ef4444'
            
            st.markdown(f"""
            <div style="background: {color}20; padding: 10px; border-radius: 5px; margin-bottom: 10px; border-left: 4px solid {color}">
                <strong>{stage}</strong><br/>
                {count:,} loans ({pct:.1f}%)<br/>
                <small>ECL: ${ecl/1e6:.2f}M</small>
            </div>
            """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Basel III Capital Adequacy
    st.markdown("### 🏛️ Basel III Capital Adequacy")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Capital ratio waterfall
        fig = go.Figure()
        
        ratios = ['CET1 Ratio', 'Tier 1 Ratio', 'Total Capital']
        values = [
            basel_results['cet1_ratio'] * 100,
            basel_results['tier1_ratio'] * 100,
            basel_results['total_capital_ratio'] * 100
        ]
        minimums = [4.5, 6.0, 8.0]
        
        fig.add_trace(go.Bar(
            name='Current Ratio',
            x=ratios,
            y=values,
            marker_color=['#3b82f6', '#6366f1', '#8b5cf6'],
            text=[f"{v:.2f}%" for v in values],
            textposition='outside'
        ))
        
        fig.add_trace(go.Scatter(
            name='Regulatory Minimum',
            x=ratios,
            y=minimums,
            mode='markers+lines',
            marker=dict(size=12, color='#ef4444', symbol='diamond'),
            line=dict(color='#ef4444', width=2, dash='dash')
        ))
        
        fig.update_layout(
            title='Capital Ratios vs Regulatory Minimums',
            yaxis_title='Ratio (%)',
            height=350,
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("#### Capital Summary")
        
        # CET1
        cet1_buffer = basel_results['cet1_ratio'] - 0.045
        st.markdown(f"""
        <div style="background: {'#10b98120' if basel_results['cet1_compliant'] else '#ef444420'}; 
                    padding: 10px; border-radius: 5px; margin-bottom: 10px;
                    border-left: 4px solid {'#10b981' if basel_results['cet1_compliant'] else '#ef4444'}">
            <strong>CET1 Capital</strong><br/>
            ${basel_results['cet1_capital']/1e6:.1f}M<br/>
            <small>Buffer: {cet1_buffer:.2%}</small>
        </div>
        """, unsafe_allow_html=True)
        
        # Total RWA
        st.markdown(f"""
        <div style="background: #3b82f620; padding: 10px; border-radius: 5px; margin-bottom: 10px;
                    border-left: 4px solid #3b82f6">
            <strong>Risk Weighted Assets</strong><br/>
            ${basel_results['total_rwa']/1e6:.1f}M<br/>
            <small>Total exposure at risk</small>
        </div>
        """, unsafe_allow_html=True)
        
        # Compliance status
        all_compliant = (basel_results['cet1_compliant'] and 
                        basel_results['tier1_compliant'] and 
                        basel_results['total_capital_compliant'])
        
        status_icon = "✅" if all_compliant else "⚠️"
        status_text = "Fully Compliant" if all_compliant else "Requires Attention"
        status_color = "#10b981" if all_compliant else "#f59e0b"
        
        st.markdown(f"""
        <div style="background: {status_color}20; padding: 15px; border-radius: 5px;
                    border: 2px solid {status_color}; text-align: center;">
            <h3 style="margin: 0; color: {status_color};">{status_icon}</h3>
            <strong style="color: {status_color};">{status_text}</strong>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Risk Heatmap
    st.markdown("### 🔥 Portfolio Risk Heatmap")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # PD vs LGD scatter
        fig = px.scatter(
            portfolio.sample(min(1000, len(portfolio))),  # Sample for performance
            x='PD',
            y='LGD',
            size='exposure_amount',
            color='IFRS9_Stage',
            color_discrete_map={1: '#10b981', 2: '#f59e0b', 3: '#ef4444'},
            title='Risk Profile: PD vs LGD',
            labels={'PD': 'Probability of Default', 'LGD': 'Loss Given Default'},
            hover_data=['loan_amount', 'credit_score']
        )
        
        fig.update_xaxes(tickformat='.1%')
        fig.update_yaxes(tickformat='.1%')
        fig.update_layout(height=350)
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Industry concentration
        if 'industry' in portfolio.columns:
            industry_exposure = portfolio.groupby('industry')['exposure_amount'].sum().sort_values(ascending=False).head(10)
            
            fig = px.pie(
                values=industry_exposure.values,
                names=industry_exposure.index,
                title='Top 10 Industry Exposures',
                hole=0.4
            )
            
            fig.update_layout(height=350)
            fig.update_traces(textposition='inside', textinfo='percent+label')
            
            st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Stress Scenario Impact
    st.markdown(f"### ⚡ Current Scenario: **{scenario}**")
    
    scenario_descriptions = {
        'Baseline': '📊 Normal economic conditions with stable growth',
        'Adverse': '⚠️ Moderate economic downturn with increased defaults',
        'Severe': '🔴 Severe recession with significant market stress'
    }
    
    st.info(scenario_descriptions.get(scenario, 'Economic stress scenario applied'))
    
    # Show impact metrics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div style="background: white; padding: 15px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
            <h4 style="margin-top: 0; color: #1e40af;">Expected Impact</h4>
            <ul style="margin-bottom: 0;">
                <li>PD increase: +15-30%</li>
                <li>LGD increase: +10-20%</li>
                <li>Stage migrations: Stage 1 → 2</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div style="background: white; padding: 15px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
            <h4 style="margin-top: 0; color: #1e40af;">Capital Impact</h4>
            <ul style="margin-bottom: 0;">
                <li>RWA increase: +12%</li>
                <li>CET1 pressure: -0.5%</li>
                <li>Buffer reduction: Moderate</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div style="background: white; padding: 15px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
            <h4 style="margin-top: 0; color: #1e40af;">Management Actions</h4>
            <ul style="margin-bottom: 0;">
                <li>Enhanced monitoring</li>
                <li>Provision buildup</li>
                <li>Capital conservation</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)


def create_risk_summary_table(portfolio, ifrs9_results, basel_results):
    """
    Create downloadable risk summary table
    """
    
    summary_data = {
        'Metric': [
            'Total Loans',
            'Total Exposure',
            'Average PD',
            'Average LGD',
            'Total ECL',
            'Stage 1 Count',
            'Stage 2 Count',
            'Stage 3 Count',
            'CET1 Ratio',
            'Tier 1 Ratio',
            'Total Capital Ratio',
            'Risk Weighted Assets'
        ],
        'Value': [
            f"{len(portfolio):,}",
            f"${portfolio['exposure_amount'].sum()/1e6:.2f}M",
            f"{portfolio['PD'].mean():.2%}",
            f"{portfolio['LGD'].mean():.2%}",
            f"${ifrs9_results['total_ecl']/1e6:.2f}M",
            f"{ifrs9_results['stage_1_count']:,}",
            f"{ifrs9_results['stage_2_count']:,}",
            f"{ifrs9_results['stage_3_count']:,}",
            f"{basel_results['cet1_ratio']:.2%}",
            f"{basel_results['tier1_ratio']:.2%}",
            f"{basel_results['total_capital_ratio']:.2%}",
            f"${basel_results['total_rwa']/1e6:.2f}M"
        ],
        'Status': [
            '✅', '✅', '⚠️', '✅', '⚠️',
            '✅', '⚠️', '🔴',
            '✅' if basel_results['cet1_compliant'] else '🔴',
            '✅' if basel_results['tier1_compliant'] else '🔴',
            '✅' if basel_results['total_capital_compliant'] else '🔴',
            '✅'
        ]
    }
    
    return pd.DataFrame(summary_data)