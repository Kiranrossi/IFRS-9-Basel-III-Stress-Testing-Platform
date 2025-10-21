# IFRS 9 & Basel III Stress Testing Platform

## 🎯 Executive Summary

**Enterprise-grade risk management platform** demonstrating comprehensive banking regulatory compliance (IFRS 9 & Basel III) with ML-powered credit risk modeling and GenAI-enhanced reporting.

Built for **Auronova Consulting** to showcase expertise in:
- ✅ Financial risk analytics and modeling
- ✅ Regulatory compliance systems (IFRS 9, Basel III)
- ✅ Machine learning for credit risk (PD/LGD/EAD)
- ✅ Stress testing and scenario analysis
- ✅ GenAI/RAG for regulatory documentation

---

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- pip package manager
- 4GB RAM minimum

### Installation

```bash
# Clone or navigate to project directory
cd IFRS9-Basel-Stress-Testing

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run application
streamlit run app.py
```

The application will open in your browser at `http://localhost:8501`

---

## 📊 Platform Capabilities

### 1. **Credit Risk Modeling (ML-Powered)**
- **PD Models:** XGBoost classifier for default prediction
- **LGD Models:** Random Forest regression for loss estimation
- **Risk Scoring:** Comprehensive 0-1000 scale risk assessment
- **Portfolio Segmentation:** Automated risk-based categorization

### 2. **IFRS 9 Compliance**
- **3-Stage Classification:** Automated loan staging (Performing/Underperforming/Defaulted)
- **ECL Calculation:** Expected Credit Loss provisioning (12-month & lifetime)
- **SICR Detection:** Significant Increase in Credit Risk identification
- **Coverage Ratios:** Real-time impairment metrics

### 3. **Basel III Capital Adequacy**
- **Capital Ratios:** CET1, Tier 1, Total Capital calculations
- **RWA Computation:** Risk Weighted Assets using standardized approach
- **Compliance Monitoring:** Real-time regulatory threshold tracking
- **Buffer Analysis:** Capital conservation and countercyclical buffers

### 4. **Stress Testing Framework**
- **Multi-Scenario Analysis:** Baseline, Adverse, Severe recession scenarios
- **Macroeconomic Shocks:** GDP, unemployment, interest rate impacts
- **Capital Impact:** Post-stress CET1 ratio projections
- **ICAAP Integration:** Internal Capital Adequacy Assessment Process

### 5. **GenAI Regulatory Assistant**
- **RAG System:** Retrieval-Augmented Generation for regulatory Q&A
- **Knowledge Base:** IFRS 9, Basel III, stress testing documentation
- **Automated Reporting:** AI-generated ICAAP summaries
- **Natural Language Explanations:** Complex risk concept clarification

---

## 🏗️ Technical Architecture

### Project Structure
```
IFRS9-Basel-Stress-Testing/
├── app.py                          # Main Streamlit application
├── requirements.txt                # Python dependencies
├── README.md                       # This file
│
├── models/                         # Core risk models
│   ├── risk_models.py              # PD/LGD/EAD ML models
│   └── regulatory_calculators.py  # IFRS 9 & Basel III engines
│
├── components/                     # UI components
│   ├── dashboard.py                # Executive dashboard
│   ├── visualizations.py           # Risk analytics charts
│   └── ai_assistant.py             # GenAI/RAG system
│
├── utils/                          # Utilities
│   ├── config.py                   # Configuration settings
│   └── data_loader.py              # Data generation & loading
│
└── assets/
    └── knowledge_base/             # Regulatory documentation
```

### Technology Stack
- **Frontend:** Streamlit (interactive dashboards)
- **ML/Data:** Scikit-learn, XGBoost, Pandas, NumPy
- **Visualization:** Plotly (interactive charts)
- **GenAI:** LangChain-ready architecture (RAG system)

---

## 📈 Key Features

### Executive Dashboard
- Real-time portfolio KPIs (exposure, PD, ECL, CET1)
- IFRS 9 stage distribution visualization
- Basel III compliance status indicators
- Risk heatmaps and concentration analysis

### Risk Analytics
- PD/LGD distribution analysis by segment
- Credit score correlation studies
- Vintage and maturity profile analysis
- Top risk loan identification

### Regulatory Compliance
- Interactive IFRS 9 stage classification
- ECL provision breakdown (Stage 1/2/3)
- Basel III capital ratio waterfall charts
- Regulatory buffer visualization

### Stress Testing
- Multi-scenario comparison (Baseline/Adverse/Severe)
- Capital impact projections under stress
- Stage migration analysis
- Management action recommendations

### AI Assistant
- Natural language regulatory Q&A
- Automated ICAAP report generation
- Risk concept explanations (PD, LGD, ECL, etc.)
- Industry-specific compliance guidance

---

## 💼 Business Value

### For Banks & Financial Institutions
- ✅ **Regulatory Compliance:** Automated IFRS 9 & Basel III calculations
- ✅ **Risk Management:** ML-powered early warning systems
- ✅ **Capital Optimization:** Real-time capital adequacy monitoring
- ✅ **Audit Ready:** Complete audit trail and documentation

### For Consultants (Auronova Context)
- ✅ **Client Presentations:** Professional, interactive dashboards
- ✅ **Rapid Analysis:** Generate insights in minutes vs. days
- ✅ **Scenario Planning:** What-if analysis for strategic decisions
- ✅ **Regulatory Updates:** AI assistant for latest guidance

---

## 🔧 Configuration

### Stress Scenarios
Edit `utils/config.py` to customize scenarios:
```python
STRESS_SCENARIOS = {
    'Severe': {
        'gdp_shock': -0.045,      # -4.5% GDP
        'pd_multiplier': 3.0,     # 3x default rates
        'lgd_multiplier': 1.35    # +35% loss severity
    }
}
```

### Regulatory Thresholds
Adjust thresholds in `utils/config.py`:
```python
BASEL3_CONFIG = {
    'cet1_minimum': 0.045,  # 4.5%
    'tier1_minimum': 0.060,
    'total_capital_minimum': 0.080
}
```

---

## 📊 Sample Data

The platform includes a synthetic portfolio generator:
- **1000+ loans** across corporate, retail, mortgage, SME
- **10 industries** with realistic concentration
- **6 geographic regions** with varying exposures
- **Realistic credit scores** (300-850 range)
- **Historical defaults** and delinquencies

Generate custom portfolios:
```python
from utils.data_loader import generate_synthetic_portfolio
portfolio = generate_synthetic_portfolio(n_loans=5000)
```

---

## 🚀 Deployment

### Streamlit Cloud (Recommended)
1. Push code to GitHub repository
2. Connect to Streamlit Cloud (streamlit.io/cloud)
3. Deploy with one click
4. Share public URL with stakeholders

### Local Deployment
```bash
streamlit run app.py --server.port 8501
```

### Docker (Optional)
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["streamlit", "run", "app.py"]
```

---

## 📚 Regulatory References

### IFRS 9 - Financial Instruments
- **Issued:** 2014, effective January 2018
- **Scope:** Classification, measurement, and impairment of financial instruments
- **Key Change:** Expected Credit Loss (ECL) vs. Incurred Loss model

### Basel III - Capital Framework
- **Issued:** 2010-2011, phased implementation
- **Scope:** Bank capital adequacy, stress testing, liquidity
- **Pillars:** Minimum capital requirements, supervisory review, market discipline

### Stress Testing
- **CCAR:** Comprehensive Capital Analysis and Review (US Fed)
- **EBA:** European Banking Authority stress tests
- **ICAAP:** Internal Capital Adequacy Assessment Process (Pillar 2)

---

## 🎓 Educational Value

### For Students/Job Seekers
- ✅ **Portfolio Project:** Demonstrates end-to-end system design
- ✅ **Domain Knowledge:** Banking risk management expertise
- ✅ **Technical Skills:** ML, data engineering, visualization
- ✅ **Business Context:** Real-world consulting use case

### Learning Resources
- [Basel Committee Publications](https://www.bis.org/bcbs/)
- [IFRS 9 Standard](https://www.ifrs.org/issued-standards/list-of-standards/ifrs-9-financial-instruments/)
- [Risk Management Fundamentals](https://www.investopedia.com/terms/r/riskmanagement.asp)

---

## 🤝 Contributing

This is a demonstration project for **Auronova Consulting application**.

For improvements:
1. Fork repository
2. Create feature branch
3. Implement changes with tests
4. Submit pull request

---

## 📧 Contact

**Developer:** MSc Data Science Candidate  
**Purpose:** Auronova Consulting Application Demo  
**Date:** October 2025

**Demonstrates expertise in:**
- Financial risk modeling and analytics
- Regulatory compliance systems (IFRS 9, Basel III)
- Machine learning for credit risk assessment
- GenAI/RAG for regulatory documentation
- Professional dashboard development

---

## ⚖️ Disclaimer

**FOR DEMONSTRATION PURPOSES ONLY**

This platform uses synthetic data and simplified regulatory calculations. For production use:
- Consult qualified risk management professionals
- Validate against regulatory guidance
- Implement proper audit controls
- Ensure data security and privacy compliance

Not intended as financial, legal, or regulatory advice.

---

## 📄 License

Educational demonstration project © 2025

---

**Built with ❤️ for Auronova Consulting**