"""
Advanced Risk Visualizations
=============================
Interactive charts and analytics for portfolio risk analysis
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

def create_risk_visualizations(portfolio, scenario):
    """
    Create comprehensive risk visualization dashboard
    """
    
    # Portfolio Overview
    st.markdown("### 📊 Portfolio Composition")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        # Loan type distribution
        if 'loan_type' in portfolio.columns:
            type_dist = portfolio.groupby('loan_type')['exposure_amount'].sum()
            
            fig = px.pie(
                values=type_dist.values,
                names=type_dist.index,
                title='Exposure by Loan Type',
                color_discrete_sequence=px.colors.qualitative.Set3
            )
            fig.update_traces(textposition='inside', textinfo='percent+label')
            fig.update_layout(height=300, showlegend=False)
            
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Credit score distribution
        fig = px.histogram(
            portfolio,
            x='credit_score',
            nbins=30,
            title='Credit Score Distribution',
            color_discrete_sequence=['#3b82f6']
        )
        fig.update_layout(height=300, showlegend=False)
        fig.update_xaxes(title='Credit Score')
        fig.update_yaxes(title='Number of Loans')
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col3:
        # Exposure by region
        if 'region' in portfolio.columns:
            region_exp = portfolio.groupby('region')['exposure_amount'].sum().sort_values(ascending=False)
            
            fig = px.bar(
                x=region_exp.values / 1e6,
                y=region_exp.index,
                orientation='h',
                title='Exposure by Region ($M)',
                color_discrete_sequence=['#8b5cf6']
            )
            fig.update_layout(height=300, showlegend=False)
            fig.update_xaxes(title='Exposure ($M)')
            fig.update_yaxes(title='')
            
            st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # Risk Metrics Analysis
    st.markdown("### 📈 Risk Metrics Deep Dive")
    
    tab1, tab2, tab3, tab4 = st.tabs([
        "PD Analysis", "LGD Analysis", "Risk Scoring", "Concentration Risk"
    ])
    
    with tab1:
        create_pd_analysis(portfolio)
    
    with tab2:
        create_lgd_analysis(portfolio)
    
    with tab3:
        create_risk_scoring_analysis(portfolio)
    
    with tab4:
        create_concentration_analysis(portfolio)
    
    st.markdown("---")
    
    # Time series and trends
    st.markdown("### 📉 Risk Trends & Evolution")
    
    col1, col2 = st.columns(2)
    
    with col1:
        create_vintage_analysis(portfolio)
    
    with col2:
        create_maturity_profile(portfolio)


def create_pd_analysis(portfolio):
    """Detailed PD analysis with segmentation"""
    
    st.markdown("#### Probability of Default (PD) Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # PD distribution
        fig = px.histogram(
            portfolio,
            x='PD',
            nbins=50,
            title='PD Distribution',
            color_discrete_sequence=['#ef4444'],
            marginal='box'
        )
        fig.update_xaxes(tickformat='.1%', title='Probability of Default')
        fig.update_yaxes(title='Frequency')
        fig.update_layout(height=350)
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Summary statistics
        st.markdown("**Summary Statistics**")
        pd_stats = portfolio['PD'].describe()
        
        col_a, col_b, col_c = st.columns(3)
        with col_a:
            st.metric("Mean PD", f"{pd_stats['mean']:.2%}")
        with col_b:
            st.metric("Median PD", f"{pd_stats['50%']:.2%}")
        with col_c:
            st.metric("95th %ile", f"{pd_stats['75%']:.2%}")
    
    with col2:
        # PD by credit score bands
        portfolio['credit_band'] = pd.cut(
            portfolio['credit_score'],
            bins=[0, 600, 650, 700, 750, 850],
            labels=['<600', '600-650', '650-700', '700-750', '750+']
        )
        
        pd_by_band = portfolio.groupby('credit_band', observed=True).agg({
            'PD': 'mean',
            'loan_id': 'count'
        }).reset_index()
        pd_by_band.columns = ['Credit Band', 'Avg PD', 'Count']
        
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        
        fig.add_trace(
            go.Bar(name='Avg PD', x=pd_by_band['Credit Band'], 
                   y=pd_by_band['Avg PD'] * 100,
                   marker_color='#ef4444'),
            secondary_y=False
        )
        
        fig.add_trace(
            go.Scatter(name='Loan Count', x=pd_by_band['Credit Band'],
                      y=pd_by_band['Count'],
                      mode='lines+markers',
                      marker_color='#3b82f6',
                      line=dict(width=3)),
            secondary_y=True
        )
        
        fig.update_xaxes(title_text='Credit Score Band')
        fig.update_yaxes(title_text='Average PD (%)', secondary_y=False)
        fig.update_yaxes(title_text='Number of Loans', secondary_y=True)
        fig.update_layout(title='PD by Credit Score Band', height=350)
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Display table
        st.dataframe(
            pd_by_band.style.format({
                'Avg PD': '{:.2%}',
                'Count': '{:,.0f}'
            }),
            use_container_width=True,
            hide_index=True
        )


def create_lgd_analysis(portfolio):
    """Detailed LGD analysis"""
    
    st.markdown("#### Loss Given Default (LGD) Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # LGD distribution by loan type
        if 'loan_type' in portfolio.columns:
            fig = px.box(
                portfolio,
                x='loan_type',
                y='LGD',
                title='LGD Distribution by Loan Type',
                color='loan_type',
                color_discrete_sequence=px.colors.qualitative.Set2
            )
            fig.update_yaxes(tickformat='.0%', title='Loss Given Default')
            fig.update_layout(height=350, showlegend=False)
            
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # LGD vs LTV scatter
        fig = px.scatter(
            portfolio.sample(min(1000, len(portfolio))),
            x='loan_to_value',
            y='LGD',
            color='IFRS9_Stage',
            title='LGD vs Loan-to-Value Ratio',
            color_discrete_map={1: '#10b981', 2: '#f59e0b', 3: '#ef4444'},
            opacity=0.6,
            trendline='ols'
        )
        fig.update_xaxes(tickformat='.0%', title='Loan-to-Value Ratio')
        fig.update_yaxes(tickformat='.0%', title='Loss Given Default')
        fig.update_layout(height=350)
        
        st.plotly_chart(fig, use_container_width=True)
    
    # LGD statistics by stage
    st.markdown("**LGD by IFRS 9 Stage**")
    
    lgd_by_stage = portfolio.groupby('IFRS9_Stage').agg({
        'LGD': ['mean', 'median', 'std', 'min', 'max'],
        'loan_id': 'count'
    }).round(4)
    
    lgd_by_stage.columns = ['Mean', 'Median', 'Std Dev', 'Min', 'Max', 'Count']
    lgd_by_stage.index = ['Stage 1', 'Stage 2', 'Stage 3']
    
    st.dataframe(
        lgd_by_stage.style.format({
            'Mean': '{:.2%}',
            'Median': '{:.2%}',
            'Std Dev': '{:.2%}',
            'Min': '{:.2%}',
            'Max': '{:.2%}',
            'Count': '{:,.0f}'
        }),
        use_container_width=True
    )


def create_risk_scoring_analysis(portfolio):
    """Risk score analysis and segmentation"""
    
    st.markdown("#### Comprehensive Risk Scoring")
    
    # Risk score distribution
    fig = px.histogram(
        portfolio,
        x='Risk_Score',
        nbins=40,
        title='Risk Score Distribution (0-1000 scale)',
        color_discrete_sequence=['#8b5cf6'],
        marginal='violin'
    )
    fig.update_layout(height=350)
    
    st.plotly_chart(fig, use_container_width=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Risk segments
        risk_segments = pd.cut(
            portfolio['Risk_Score'],
            bins=[0, 200, 400, 600, 1000],
            labels=['Low', 'Medium', 'High', 'Very High']
        )
        
        segment_summary = portfolio.groupby(risk_segments, observed=True).agg({
            'loan_id': 'count',
            'exposure_amount': 'sum',
            'ECL': 'sum'
        }).reset_index()
        segment_summary.columns = ['Risk Segment', 'Count', 'Exposure', 'ECL']
        
        # Stacked bar chart
        fig = go.Figure()
        
        fig.add_trace(go.Bar(
            name='Exposure',
            x=segment_summary['Risk Segment'],
            y=segment_summary['Exposure'] / 1e6,
            marker_color='#3b82f6'
        ))
        
        fig.add_trace(go.Bar(
            name='ECL',
            x=segment_summary['Risk Segment'],
            y=segment_summary['ECL'] / 1e6,
            marker_color='#ef4444'
        ))
        
        fig.update_layout(
            title='Exposure and ECL by Risk Segment',
            barmode='group',
            yaxis_title='Amount ($M)',
            height=350
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Risk segment table
        st.markdown("**Risk Segment Summary**")
        
        segment_summary['ECL Rate'] = segment_summary['ECL'] / segment_summary['Exposure']
        segment_summary['% of Portfolio'] = (segment_summary['Exposure'] / segment_summary['Exposure'].sum()) * 100
        
        st.dataframe(
            segment_summary.style.format({
                'Count': '{:,.0f}',
                'Exposure': '${:,.0f}',
                'ECL': '${:,.0f}',
                'ECL Rate': '{:.2%}',
                '% of Portfolio': '{:.1f}%'
            }),
            use_container_width=True,
            hide_index=True
        )
        
        # Top risk loans
        st.markdown("**Top 10 Riskiest Loans**")
        
        top_risk = portfolio.nlargest(10, 'Risk_Score')[
            ['loan_id', 'loan_amount', 'Risk_Score', 'PD', 'LGD', 'IFRS9_Stage']
        ]
        
        st.dataframe(
            top_risk.style.format({
                'loan_amount': '${:,.0f}',
                'Risk_Score': '{:.0f}',
                'PD': '{:.2%}',
                'LGD': '{:.2%}'
            }),
            use_container_width=True,
            hide_index=True
        )


def create_concentration_analysis(portfolio):
    """Concentration risk analysis"""
    
    st.markdown("#### Concentration Risk Metrics")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Industry concentration
        if 'industry' in portfolio.columns:
            industry_exp = portfolio.groupby('industry')['exposure_amount'].sum().sort_values(ascending=False)
            
            # Calculate HHI (Herfindahl-Hirschman Index)
            total_exp = industry_exp.sum()
            market_shares = (industry_exp / total_exp)
            hhi = (market_shares ** 2).sum()
            
            st.metric(
                "Industry HHI",
                f"{hhi:.3f}",
                help="HHI > 0.25 = High concentration"
            )
            
            concentration_level = "High" if hhi > 0.25 else "Moderate" if hhi > 0.15 else "Low"
            color = "#ef4444" if hhi > 0.25 else "#f59e0b" if hhi > 0.15 else "#10b981"
            
            st.markdown(f"""
            <div style="background: {color}20; padding: 10px; border-radius: 5px; border-left: 4px solid {color}">
                <strong>Concentration Level: {concentration_level}</strong>
            </div>
            """, unsafe_allow_html=True)
            
            # Top 5 industries
            fig = px.bar(
                x=industry_exp.head(10).values / 1e6,
                y=industry_exp.head(10).index,
                orientation='h',
                title='Top 10 Industry Exposures ($M)',
                color_discrete_sequence=['#6366f1']
            )
            fig.update_layout(height=350, showlegend=False)
            fig.update_xaxes(title='Exposure ($M)')
            fig.update_yaxes(title='')
            
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Geographic concentration
        if 'region' in portfolio.columns:
            region_exp = portfolio.groupby('region')['exposure_amount'].sum()
            
            fig = px.treemap(
                names=region_exp.index,
                parents=[''] * len(region_exp),
                values=region_exp.values,
                title='Geographic Exposure Distribution',
                color=region_exp.values,
                color_continuous_scale='Blues'
            )
            fig.update_layout(height=350)
            
            st.plotly_chart(fig, use_container_width=True)
        
        # Single name concentration
        st.markdown("**Large Exposure Analysis**")
        
        # Top 10 borrowers
        top_borrowers = portfolio.nlargest(10, 'exposure_amount')[
            ['loan_id', 'exposure_amount', 'PD', 'ECL']
        ]
        top_borrowers['% of Portfolio'] = (top_borrowers['exposure_amount'] / portfolio['exposure_amount'].sum()) * 100
        
        st.dataframe(
            top_borrowers.style.format({
                'exposure_amount': '${:,.0f}',
                'PD': '{:.2%}',
                'ECL': '${:,.0f}',
                '% of Portfolio': '{:.2f}%'
            }),
            use_container_width=True,
            hide_index=True
        )


def create_vintage_analysis(portfolio):
    """Analyze performance by loan vintage"""
    
    st.markdown("#### Vintage Analysis")
    
    if 'origination_date' in portfolio.columns:
        portfolio['vintage_year'] = pd.to_datetime(portfolio['origination_date']).dt.year
        
        vintage_perf = portfolio.groupby('vintage_year').agg({
            'PD': 'mean',
            'ECL': 'sum',
            'loan_id': 'count'
        }).reset_index()
        vintage_perf.columns = ['Year', 'Avg PD', 'Total ECL', 'Count']
        
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        
        fig.add_trace(
            go.Bar(name='Avg PD', x=vintage_perf['Year'],
                   y=vintage_perf['Avg PD'] * 100,
                   marker_color='#ef4444'),
            secondary_y=False
        )
        
        fig.add_trace(
            go.Scatter(name='Loan Count', x=vintage_perf['Year'],
                      y=vintage_perf['Count'],
                      mode='lines+markers',
                      marker_color='#3b82f6',
                      line=dict(width=3)),
            secondary_y=True
        )
        
        fig.update_xaxes(title_text='Origination Year')
        fig.update_yaxes(title_text='Average PD (%)', secondary_y=False)
        fig.update_yaxes(title_text='Number of Loans', secondary_y=True)
        fig.update_layout(title='Performance by Vintage', height=350)
        
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Vintage data not available in portfolio")


def create_maturity_profile(portfolio):
    """Analyze portfolio maturity structure"""
    
    st.markdown("#### Maturity Profile")
    
    # Create maturity buckets
    portfolio['maturity_bucket'] = pd.cut(
        portfolio['term_months'],
        bins=[0, 12, 24, 36, 60, 120],
        labels=['0-1Y', '1-2Y', '2-3Y', '3-5Y', '5Y+']
    )
    
    maturity_summary = portfolio.groupby('maturity_bucket', observed=True).agg({
        'exposure_amount': 'sum',
        'ECL': 'sum',
        'loan_id': 'count'
    }).reset_index()
    maturity_summary.columns = ['Maturity', 'Exposure', 'ECL', 'Count']
    
    # Stacked area chart
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        x=maturity_summary['Maturity'],
        y=maturity_summary['Exposure'] / 1e6,
        name='Exposure',
        marker_color='#3b82f6'
    ))
    
    fig.update_layout(
        title='Exposure by Maturity Bucket',
        xaxis_title='Time to Maturity',
        yaxis_title='Exposure ($M)',
        height=350
    )
    
    st.plotly_chart(fig, use_container_width=True)