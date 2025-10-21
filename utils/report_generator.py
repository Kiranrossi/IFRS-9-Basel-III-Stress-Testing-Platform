"""
Enhanced Report Generation Module
==================================
Generate comprehensive PDF and DOCX reports with ALL sections
Includes: Dashboard, Risk Analytics, Compliance, Stress Testing, and Charts
"""

from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.pdfgen import canvas
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import matplotlib.pyplot as plt
import seaborn as sns
import io
from datetime import datetime
import pandas as pd
import numpy as np

class EnhancedReportGenerator:
    """Generate comprehensive professional reports with all analytics"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._create_custom_styles()
        sns.set_style("whitegrid")
        plt.rcParams['font.size'] = 10
    
    def _create_custom_styles(self):
        """Create custom paragraph styles"""
        self.title_style = ParagraphStyle(
            'CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=26,
            textColor=colors.HexColor('#1e3a8a'),
            spaceAfter=20,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )
        
        self.heading1_style = ParagraphStyle(
            'CustomHeading1',
            parent=self.styles['Heading1'],
            fontSize=18,
            textColor=colors.HexColor('#1e40af'),
            spaceAfter=12,
            spaceBefore=20,
            fontName='Helvetica-Bold'
        )
        
        self.heading2_style = ParagraphStyle(
            'CustomHeading2',
            parent=self.styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#3b82f6'),
            spaceAfter=8,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        )
        
        self.body_style = ParagraphStyle(
            'CustomBody',
            parent=self.styles['Normal'],
            fontSize=11,
            alignment=TA_JUSTIFY,
            spaceAfter=6
        )
    
    def _create_chart_stage_distribution(self, ifrs9_results):
        """Create IFRS 9 stage distribution chart"""
        fig, ax = plt.subplots(figsize=(8, 5))
        
        stages = ['Stage 1\n(Performing)', 'Stage 2\n(Underperforming)', 'Stage 3\n(Defaulted)']
        counts = [
            ifrs9_results['stage_1_count'],
            ifrs9_results['stage_2_count'],
            ifrs9_results['stage_3_count']
        ]
        colors_chart = ['#10b981', '#f59e0b', '#ef4444']
        
        bars = ax.bar(stages, counts, color=colors_chart, edgecolor='black', linewidth=1.5)
        
        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{int(height):,}',
                   ha='center', va='bottom', fontweight='bold', fontsize=11)
        
        ax.set_ylabel('Number of Loans', fontsize=12, fontweight='bold')
        ax.set_title('IFRS 9 Stage Distribution', fontsize=14, fontweight='bold', pad=15)
        ax.grid(axis='y', alpha=0.3, linestyle='--')
        ax.set_axisbelow(True)
        
        plt.tight_layout()
        
        buffer = io.BytesIO()
        plt.savefig(buffer, format='png', bbox_inches='tight', dpi=150)
        buffer.seek(0)
        plt.close()
        
        return buffer
    
    def _create_chart_capital_ratios(self, basel_results):
        """Create Basel III capital ratios chart"""
        fig, ax = plt.subplots(figsize=(8, 5))
        
        categories = ['CET1 Ratio', 'Tier 1 Ratio', 'Total Capital']
        actual = [
            basel_results['cet1_ratio'] * 100,
            basel_results['tier1_ratio'] * 100,
            basel_results['total_capital_ratio'] * 100
        ]
        minimums = [4.5, 6.0, 8.0]
        
        x = np.arange(len(categories))
        width = 0.35
        
        bars1 = ax.bar(x - width/2, actual, width, label='Current Ratio',
                       color='#3b82f6', edgecolor='black', linewidth=1.5)
        bars2 = ax.bar(x + width/2, minimums, width, label='Regulatory Minimum',
                       color='#ef4444', alpha=0.7, edgecolor='black', linewidth=1.5)
        
        # Add value labels
        for bars in [bars1, bars2]:
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'{height:.1f}%',
                       ha='center', va='bottom', fontweight='bold', fontsize=10)
        
        ax.set_ylabel('Ratio (%)', fontsize=12, fontweight='bold')
        ax.set_title('Basel III Capital Ratios vs Regulatory Minimums', 
                    fontsize=14, fontweight='bold', pad=15)
        ax.set_xticks(x)
        ax.set_xticklabels(categories)
        ax.legend(loc='upper left', fontsize=10)
        ax.grid(axis='y', alpha=0.3, linestyle='--')
        ax.set_axisbelow(True)
        
        plt.tight_layout()
        
        buffer = io.BytesIO()
        plt.savefig(buffer, format='png', bbox_inches='tight', dpi=150)
        buffer.seek(0)
        plt.close()
        
        return buffer
    
    def _create_chart_ecl_breakdown(self, ifrs9_results):
        """Create ECL breakdown pie chart"""
        fig, ax = plt.subplots(figsize=(7, 5))
        
        labels = ['Stage 1', 'Stage 2', 'Stage 3']
        sizes = [
            ifrs9_results['stage_1_ecl'],
            ifrs9_results['stage_2_ecl'],
            ifrs9_results['stage_3_ecl']
        ]
        colors_chart = ['#10b981', '#f59e0b', '#ef4444']
        explode = (0.05, 0.05, 0.1)
        
        wedges, texts, autotexts = ax.pie(sizes, explode=explode, labels=labels,
                                           colors=colors_chart, autopct='%1.1f%%',
                                           shadow=True, startangle=90,
                                           textprops={'fontsize': 11, 'fontweight': 'bold'})
        
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontsize(12)
            autotext.set_fontweight('bold')
        
        ax.set_title('ECL Provision Distribution by Stage', 
                    fontsize=14, fontweight='bold', pad=15)
        
        plt.tight_layout()
        
        buffer = io.BytesIO()
        plt.savefig(buffer, format='png', bbox_inches='tight', dpi=150)
        buffer.seek(0)
        plt.close()
        
        return buffer
    
    def _create_chart_pd_lgd_scatter(self, portfolio):
        """Create PD vs LGD scatter plot"""
        fig, ax = plt.subplots(figsize=(8, 5))
        
        # Sample data for performance
        sample_data = portfolio.sample(min(1000, len(portfolio)))
        
        stage_colors = {1: '#10b981', 2: '#f59e0b', 3: '#ef4444'}
        stage_labels = {1: 'Stage 1', 2: 'Stage 2', 3: 'Stage 3'}
        
        for stage in [1, 2, 3]:
            stage_data = sample_data[sample_data['IFRS9_Stage'] == stage]
            ax.scatter(stage_data['PD'] * 100, stage_data['LGD'] * 100,
                      c=stage_colors[stage], label=stage_labels[stage],
                      alpha=0.6, s=50, edgecolors='black', linewidth=0.5)
        
        ax.set_xlabel('Probability of Default (%)', fontsize=12, fontweight='bold')
        ax.set_ylabel('Loss Given Default (%)', fontsize=12, fontweight='bold')
        ax.set_title('Risk Profile: PD vs LGD by IFRS 9 Stage', 
                    fontsize=14, fontweight='bold', pad=15)
        ax.legend(loc='best', fontsize=10)
        ax.grid(True, alpha=0.3, linestyle='--')
        
        plt.tight_layout()
        
        buffer = io.BytesIO()
        plt.savefig(buffer, format='png', bbox_inches='tight', dpi=150)
        buffer.seek(0)
        plt.close()
        
        return buffer
    
    def _create_chart_exposure_by_type(self, portfolio):
        """Create exposure by loan type chart"""
        if 'loan_type' not in portfolio.columns:
            return None
        
        fig, ax = plt.subplots(figsize=(8, 5))
        
        type_exposure = portfolio.groupby('loan_type')['exposure_amount'].sum() / 1e6
        type_exposure = type_exposure.sort_values(ascending=True)
        
        bars = ax.barh(type_exposure.index, type_exposure.values,
                       color='#6366f1', edgecolor='black', linewidth=1.5)
        
        # Add value labels
        for i, bar in enumerate(bars):
            width = bar.get_width()
            ax.text(width, bar.get_y() + bar.get_height()/2.,
                   f'${width:.1f}M',
                   ha='left', va='center', fontweight='bold', fontsize=10)
        
        ax.set_xlabel('Exposure ($ Millions)', fontsize=12, fontweight='bold')
        ax.set_title('Total Exposure by Loan Type', fontsize=14, fontweight='bold', pad=15)
        ax.grid(axis='x', alpha=0.3, linestyle='--')
        ax.set_axisbelow(True)
        
        plt.tight_layout()
        
        buffer = io.BytesIO()
        plt.savefig(buffer, format='png', bbox_inches='tight', dpi=150)
        buffer.seek(0)
        plt.close()
        
        return buffer
    
    def generate_comprehensive_pdf(self, portfolio, ifrs9_results, basel_results, 
                                   scenario, stress_results=None):
        """
        Generate COMPREHENSIVE PDF report with ALL sections
        
        Includes:
        - Executive Dashboard
        - Risk Analytics
        - Regulatory Compliance
        - Stress Testing
        - Charts and visualizations
        """
        
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            topMargin=0.75*inch,
            bottomMargin=0.75*inch,
            leftMargin=0.75*inch,
            rightMargin=0.75*inch
        )
        
        story = []
        
        # ============ COVER PAGE ============
        story.append(Spacer(1, 1.5*inch))
        
        title = Paragraph(
            "IFRS 9 & Basel III<br/>Comprehensive Risk Management Report",
            self.title_style
        )
        story.append(title)
        story.append(Spacer(1, 0.5*inch))
        
        # Company logo placeholder
        story.append(Paragraph(
            "<b>BANKING RISK MANAGEMENT PLATFORM</b>",
            ParagraphStyle('center', parent=self.styles['Normal'], 
                          alignment=TA_CENTER, fontSize=14, textColor=colors.HexColor('#3b82f6'))
        ))
        
        story.append(Spacer(1, 1*inch))
        
        # Report metadata
        meta_data = [
            ['Report Date:', datetime.now().strftime('%B %d, %Y')],
            ['Report Time:', datetime.now().strftime('%H:%M:%S')],
            ['Stress Scenario:', scenario],
            ['Portfolio Size:', f'{len(portfolio):,} loans'],
            ['Total Exposure:', f'${portfolio["exposure_amount"].sum()/1e6:.1f}M'],
            ['Report Type:', 'Comprehensive Risk Analysis']
        ]
        
        meta_table = Table(meta_data, colWidths=[2*inch, 3*inch])
        meta_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
            ('ALIGN', (1, 0), (1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#1e40af')),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ]))
        
        story.append(meta_table)
        story.append(PageBreak())
        
        # ============ SECTION 1: EXECUTIVE SUMMARY ============
        story.append(Paragraph("1. EXECUTIVE SUMMARY", self.heading1_style))
        story.append(Spacer(1, 0.2*inch))
        
        story.append(Paragraph(
            "This comprehensive risk management report provides a detailed analysis of the bank's "
            "portfolio under IFRS 9 and Basel III frameworks. The analysis includes credit risk "
            "assessment, regulatory compliance evaluation, and stress testing results.",
            self.body_style
        ))
        story.append(Spacer(1, 0.15*inch))
        
        # Key metrics table
        summary_data = [
            ['Metric', 'Value', 'Status', 'Commentary'],
            ['Total Exposure', 
             f"${portfolio['exposure_amount'].sum()/1e6:.1f}M", 
             '●',
             'Total outstanding loans'],
            ['Average PD', 
             f"{portfolio['PD'].mean():.2%}", 
             '●' if portfolio['PD'].mean() < 0.10 else '◐',
             'Portfolio default probability'],
            ['Total ECL Provision', 
             f"${ifrs9_results['total_ecl']/1e6:.2f}M", 
             '●',
             f"{ifrs9_results['ecl_coverage_ratio']:.1%} coverage ratio"],
            ['CET1 Ratio', 
             f"{basel_results['cet1_ratio']:.2%}", 
             '●' if basel_results['cet1_compliant'] else '○',
             'Compliant' if basel_results['cet1_compliant'] else 'Below minimum'],
            ['Risk Weighted Assets', 
             f"${basel_results['total_rwa']/1e6:.1f}M", 
             '●',
             'Basel III RWA calculation'],
        ]
        
        summary_table = Table(summary_data, colWidths=[1.8*inch, 1.2*inch, 0.5*inch, 3*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1e3a8a')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('ALIGN', (2, 0), (2, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('TOPPADDING', (0, 1), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
        ]))
        
        story.append(summary_table)
        story.append(PageBreak())
        
        # ============ SECTION 2: IFRS 9 IMPAIRMENT ANALYSIS ============
        story.append(Paragraph("2. IFRS 9 IMPAIRMENT ANALYSIS", self.heading1_style))
        story.append(Spacer(1, 0.2*inch))
        
        story.append(Paragraph(
            "<b>2.1 Three-Stage Impairment Model</b>",
            self.heading2_style
        ))
        
        story.append(Paragraph(
            "IFRS 9 requires classification of financial assets into three stages based on "
            "changes in credit quality since initial recognition. Each stage has different "
            "impairment measurement requirements:",
            self.body_style
        ))
        story.append(Spacer(1, 0.1*inch))
        
        # Stage descriptions
        stage_desc = [
            ['Stage', 'Description', 'ECL Measurement', 'Interest'],
            ['Stage 1', 'Performing loans with no SICR', '12-month ECL', 'Gross carrying amount'],
            ['Stage 2', 'SICR but not credit-impaired', 'Lifetime ECL', 'Gross carrying amount'],
            ['Stage 3', 'Credit-impaired / defaulted', 'Lifetime ECL', 'Net carrying amount'],
        ]
        
        stage_table = Table(stage_desc, colWidths=[0.8*inch, 2.2*inch, 1.5*inch, 1.8*inch])
        stage_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#10b981')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))
        
        story.append(stage_table)
        story.append(Spacer(1, 0.2*inch))
        
        # Portfolio distribution by stage
        story.append(Paragraph(
            "<b>2.2 Portfolio Stage Distribution</b>",
            self.heading2_style
        ))
        
        ifrs9_data = [
            ['Stage', 'Loan Count', '% of Total', 'Total Exposure', 'ECL Provision', 'ECL Rate'],
            ['Stage 1 (Performing)', 
             f"{ifrs9_results['stage_1_count']:,}",
             f"{ifrs9_results['stage_1_count']/len(portfolio)*100:.1f}%",
             f"${ifrs9_results['stage_1_exposure']/1e6:.2f}M",
             f"${ifrs9_results['stage_1_ecl']/1e6:.2f}M",
             f"{ifrs9_results['stage_1_ecl']/ifrs9_results['stage_1_exposure']*100:.2f}%" if ifrs9_results['stage_1_exposure'] > 0 else "0%"],
            ['Stage 2 (Underperforming)',
             f"{ifrs9_results['stage_2_count']:,}",
             f"{ifrs9_results['stage_2_count']/len(portfolio)*100:.1f}%",
             f"${ifrs9_results['stage_2_exposure']/1e6:.2f}M",
             f"${ifrs9_results['stage_2_ecl']/1e6:.2f}M",
             f"{ifrs9_results['stage_2_ecl']/ifrs9_results['stage_2_exposure']*100:.2f}%" if ifrs9_results['stage_2_exposure'] > 0 else "0%"],
            ['Stage 3 (Defaulted)',
             f"{ifrs9_results['stage_3_count']:,}",
             f"{ifrs9_results['stage_3_count']/len(portfolio)*100:.1f}%",
             f"${ifrs9_results['stage_3_exposure']/1e6:.2f}M",
             f"${ifrs9_results['stage_3_ecl']/1e6:.2f}M",
             f"{ifrs9_results['stage_3_ecl']/ifrs9_results['stage_3_exposure']*100:.2f}%" if ifrs9_results['stage_3_exposure'] > 0 else "0%"],
            ['Total', 
             f"{len(portfolio):,}",
             "100.0%",
             f"${ifrs9_results['total_exposure']/1e6:.2f}M",
             f"${ifrs9_results['total_ecl']/1e6:.2f}M",
             f"{ifrs9_results['ecl_coverage_ratio']*100:.2f}%"],
        ]
        
        ifrs9_table = Table(ifrs9_data, colWidths=[1.5*inch, 1*inch, 0.8*inch, 1.2*inch, 1.2*inch, 0.8*inch])
        ifrs9_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3b82f6')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (0, -1), 'LEFT'),
            ('ALIGN', (1, 0), (-1, -1), 'RIGHT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('BACKGROUND', (0, 1), (-1, 1), colors.HexColor('#d1fae5')),
            ('BACKGROUND', (0, 2), (-1, 2), colors.HexColor('#fed7aa')),
            ('BACKGROUND', (0, 3), (-1, 3), colors.HexColor('#fecaca')),
            ('BACKGROUND', (0, 4), (-1, 4), colors.HexColor('#e0e7ff')),
            ('FONTNAME', (0, 4), (-1, 4), 'Helvetica-Bold'),
        ]))
        
        story.append(ifrs9_table)
        story.append(Spacer(1, 0.2*inch))
        
        # Add stage distribution chart
        chart_buffer = self._create_chart_stage_distribution(ifrs9_results)
        story.append(Image(chart_buffer, width=5.5*inch, height=3.5*inch))
        
        story.append(PageBreak())
        
        # ECL breakdown
        story.append(Paragraph(
            "<b>2.3 Expected Credit Loss Breakdown</b>",
            self.heading2_style
        ))
        
        story.append(Paragraph(
            f"Total ECL provisions amount to ${ifrs9_results['total_ecl']/1e6:.2f}M, "
            f"representing {ifrs9_results['ecl_coverage_ratio']:.2%} of total exposure. "
            f"Stage 3 loans account for {ifrs9_results['stage_3_ecl']/ifrs9_results['total_ecl']*100:.1f}% "
            f"of total provisions despite representing only "
            f"{ifrs9_results['stage_3_count']/len(portfolio)*100:.1f}% of the loan count.",
            self.body_style
        ))
        story.append(Spacer(1, 0.15*inch))
        
        # ECL pie chart
        ecl_chart = self._create_chart_ecl_breakdown(ifrs9_results)
        story.append(Image(ecl_chart, width=5*inch, height=3.5*inch))
        
        story.append(PageBreak())
        
        # ============ SECTION 3: BASEL III CAPITAL ADEQUACY ============
        story.append(Paragraph("3. BASEL III CAPITAL ADEQUACY", self.heading1_style))
        story.append(Spacer(1, 0.2*inch))
        
        story.append(Paragraph(
            "<b>3.1 Capital Requirements Framework</b>",
            self.heading2_style
        ))
        
        story.append(Paragraph(
            "Basel III establishes minimum capital requirements to ensure banks maintain adequate "
            "capital buffers to absorb losses during periods of stress. The framework includes "
            "three tiers of capital with progressively stringent requirements:",
            self.body_style
        ))
        story.append(Spacer(1, 0.1*inch))
        
        # Capital requirements table
        capital_req = [
            ['Capital Type', 'Minimum Required', 'Current Ratio', 'Buffer', 'Status'],
            ['CET1 (Common Equity Tier 1)', 
             '4.50%',
             f"{basel_results['cet1_ratio']:.2%}",
             f"{(basel_results['cet1_ratio']-0.045)*100:.2f}%",
             '✓ Compliant' if basel_results['cet1_compliant'] else '✗ Non-Compliant'],
            ['Tier 1 Capital', 
             '6.00%',
             f"{basel_results['tier1_ratio']:.2%}",
             f"{(basel_results['tier1_ratio']-0.06)*100:.2f}%",
             '✓ Compliant' if basel_results['tier1_compliant'] else '✗ Non-Compliant'],
            ['Total Capital', 
             '8.00%',
             f"{basel_results['total_capital_ratio']:.2%}",
             f"{(basel_results['total_capital_ratio']-0.08)*100:.2f}%",
             '✓ Compliant' if basel_results['total_capital_compliant'] else '✗ Non-Compliant'],
        ]
        
        capital_table = Table(capital_req, colWidths=[2*inch, 1.2*inch, 1.2*inch, 1*inch, 1.5*inch])
        capital_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1e3a8a')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (0, -1), 'LEFT'),
            ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
        ]))
        
        story.append(capital_table)
        story.append(Spacer(1, 0.2*inch))
        
        # Capital ratios chart
        capital_chart = self._create_chart_capital_ratios(basel_results)
        story.append(Image(capital_chart, width=5.5*inch, height=3.5*inch))
        
        story.append(Spacer(1, 0.2*inch))
        
        story.append(Paragraph(
            "<b>3.2 Risk Weighted Assets (RWA)</b>",
            self.heading2_style
        ))
        
        story.append(Paragraph(
            f"Total RWA amounts to ${basel_results['total_rwa']/1e6:.1f}M. "
            f"RWA calculation incorporates credit risk, counterparty risk, and operational risk. "
            f"The bank's current capital position provides a buffer of "
            f"{basel_results['capital_buffer']:.2%} above the CET1 minimum requirement.",
            self.body_style
        ))
        
        story.append(PageBreak())
        
        # ============ SECTION 4: RISK ANALYTICS ============
        story.append(Paragraph("4. PORTFOLIO RISK ANALYTICS", self.heading1_style))
        story.append(Spacer(1, 0.2*inch))
        
        story.append(Paragraph(
            "<b>4.1 Credit Risk Metrics</b>",
            self.heading2_style
        ))
        
        # Risk metrics summary
        risk_metrics = [
            ['Risk Metric', 'Mean', 'Median', 'Std Dev', '95th Percentile'],
            ['Probability of Default (PD)', 
             f"{portfolio['PD'].mean():.2%}",
             f"{portfolio['PD'].median():.2%}",
             f"{portfolio['PD'].std():.2%}",
             f"{portfolio['PD'].quantile(0.95):.2%}"],
            ['Loss Given Default (LGD)', 
             f"{portfolio['LGD'].mean():.2%}",
             f"{portfolio['LGD'].median():.2%}",
             f"{portfolio['LGD'].std():.2%}",
             f"{portfolio['LGD'].quantile(0.95):.2%}"],
            ['Credit Score', 
             f"{portfolio['credit_score'].mean():.0f}",
             f"{portfolio['credit_score'].median():.0f}",
             f"{portfolio['credit_score'].std():.0f}",
             f"{portfolio['credit_score'].quantile(0.05):.0f}"],
        ]
        
        risk_table = Table(risk_metrics, colWidths=[1.8*inch, 1.2*inch, 1.2*inch, 1.2*inch, 1.2*inch])
        risk_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#8b5cf6')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (0, -1), 'LEFT'),
            ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
        ]))
        
        story.append(risk_table)
        story.append(Spacer(1, 0.2*inch))
        
        # PD vs LGD scatter
        scatter_chart = self._create_chart_pd_lgd_scatter(portfolio)
        story.append(Image(scatter_chart, width=5.5*inch, height=3.5*inch))
        
        story.append(Spacer(1, 0.2*inch))
        
        story.append(Paragraph(
            "<b>4.2 Portfolio Composition</b>",
            self.heading2_style
        ))
        
        # Loan type distribution
        if 'loan_type' in portfolio.columns:
            type_dist = portfolio.groupby('loan_type').agg({
                'loan_id': 'count',
                'exposure_amount': 'sum',
                'PD': 'mean'
            }).reset_index()
            
            type_data = [['Loan Type', 'Count', '% of Total', 'Exposure', 'Avg PD']]
            for _, row in type_dist.iterrows():
                type_data.append([
                    row['loan_type'].capitalize(),
                    f"{row['loan_id']:,}",
                    f"{row['loan_id']/len(portfolio)*100:.1f}%",
                    f"${row['exposure_amount']/1e6:.2f}M",
                    f"{row['PD']:.2%}"
                ])
            
            type_table = Table(type_data, colWidths=[1.5*inch, 1*inch, 1*inch, 1.5*inch, 1*inch])
            type_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#6366f1')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (0, -1), 'LEFT'),
                ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ]))
            
            story.append(type_table)
            story.append(Spacer(1, 0.15*inch))
            
            # Exposure by type chart
            type_chart = self._create_chart_exposure_by_type(portfolio)
            if type_chart:
                story.append(Image(type_chart, width=5.5*inch, height=3.5*inch))
        
        story.append(PageBreak())
        
        # ============ SECTION 5: STRESS TESTING ============
        if stress_results is not None:
            story.append(Paragraph("5. STRESS TESTING RESULTS", self.heading1_style))
            story.append(Spacer(1, 0.2*inch))
            
            story.append(Paragraph(
                "Stress testing evaluates the portfolio's resilience under adverse economic scenarios. "
                "Three scenarios are analyzed: Baseline (normal conditions), Adverse (moderate recession), "
                "and Severe (deep recession). Each scenario applies multipliers to PD and LGD to simulate "
                "deteriorating credit conditions.",
                self.body_style
            ))
            story.append(Spacer(1, 0.15*inch))
            
            # Stress test results table
            stress_data = [
                ['Scenario', 'GDP Impact', 'PD Multiplier', 'Total ECL', 'CET1 Ratio', 'Status']
            ]
            
            for _, row in stress_results.iterrows():
                stress_data.append([
                    row['scenario'],
                    f"{row['gdp_shock']:.1%}",
                    f"{row['pd_multiplier']:.1f}x",
                    f"${row['total_ecl']/1e6:.2f}M",
                    f"{row['cet1_ratio']:.2%}",
                    '✓' if row['cet1_ratio'] >= 0.045 else '✗'
                ])
            
            stress_table = Table(stress_data, colWidths=[1.2*inch, 1*inch, 1*inch, 1.3*inch, 1.2*inch, 0.8*inch])
            stress_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#ef4444')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('BACKGROUND', (0, 1), (-1, 1), colors.HexColor('#d1fae5')),
                ('BACKGROUND', (0, 2), (-1, 2), colors.HexColor('#fed7aa')),
                ('BACKGROUND', (0, 3), (-1, 3), colors.HexColor('#fecaca')),
            ]))
            
            story.append(stress_table)
        
        story.append(Spacer(1, 0.3*inch))
        
        # ============ SECTION 6: MANAGEMENT RECOMMENDATIONS ============
        story.append(Paragraph("6. MANAGEMENT ACTIONS & RECOMMENDATIONS", self.heading1_style))
        story.append(Spacer(1, 0.2*inch))
        
        recommendations = [
            ("Credit Risk Monitoring", 
             f"Implement enhanced monitoring for {ifrs9_results['stage_2_count']:,} Stage 2 loans "
             "showing signs of credit deterioration. Focus on early intervention strategies."),
            
            ("Capital Management",
             f"Maintain current capital buffer of {basel_results['capital_buffer']:.2%} above minimum "
             "requirements. Consider dividend restrictions if buffer falls below 1.0%."),
            
            ("Provisioning Strategy",
             f"Current ECL coverage of {ifrs9_results['ecl_coverage_ratio']:.2%} is "
             f"{'adequate' if ifrs9_results['ecl_coverage_ratio'] > 0.03 else 'below recommended levels'}. "
             "Review provisioning models quarterly."),
            
            ("Concentration Risk",
             "Diversify portfolio across industries and geographies to reduce concentration risk. "
             "Monitor top 10 exposures representing significant single-name concentrations."),
            
            ("Stress Testing",
             "Conduct quarterly stress tests with updated macroeconomic assumptions. "
             "Develop contingency plans for severe adverse scenarios."),
        ]
        
        for i, (title, desc) in enumerate(recommendations, 1):
            story.append(Paragraph(f"<b>{i}. {title}</b>", self.heading2_style))
            story.append(Paragraph(desc, self.body_style))
            story.append(Spacer(1, 0.1*inch))
        
        story.append(Spacer(1, 0.3*inch))
        
        # ============ FOOTER ============
        story.append(Paragraph(
            "<i>This report is generated for internal management purposes only and contains "
            "confidential information. Distribution outside the organization requires approval "
            "from the Chief Risk Officer.</i>",
            ParagraphStyle('footer', parent=self.styles['Normal'], 
                          fontSize=9, textColor=colors.grey, alignment=TA_CENTER, italic=True)
        ))
        
        story.append(Paragraph(
            f"<i>Generated by IFRS 9 & Basel III Platform | {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</i>",
            ParagraphStyle('footer2', parent=self.styles['Normal'], 
                          fontSize=8, textColor=colors.grey, alignment=TA_CENTER, italic=True)
        ))
        
        # Build PDF
        doc.build(story)
        buffer.seek(0)
        return buffer