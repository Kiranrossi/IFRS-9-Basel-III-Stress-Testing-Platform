"""
FIXED AI Regulatory Assistant with Groq API & Internet Search
==============================================================
Working chatbot with functional buttons and real-time internet search
"""

import os
from groq import Groq
from duckduckgo_search import DDGS
import streamlit as st
from dotenv import load_dotenv  # ADD THIS LINE

# Load environment variables from .env file
load_dotenv()  # ADD THIS LINE

class FixedRegulatoryAIAssistant:
    """
    AI Assistant powered by Groq API with WORKING internet search
    """
    
    def __init__(self, api_key=None):
        # FIXED: Proper environment variable handling
        self.api_key = api_key or os.getenv("GROQ_API_KEY")
        self.client = None
        self.knowledge_base = self._load_knowledge_base()
        
        if self.api_key:
            try:
                self.client = Groq(api_key=self.api_key)
                print("✅ Groq API initialized successfully!")
            except Exception as e:
                print(f"❌ Groq API initialization failed: {e}")
                self.client = None
        else:
            print("⚠️ No Groq API key found!")
            print("Please set GROQ_API_KEY in .env file or environment variable")
    
    def _load_knowledge_base(self):
        """Load regulatory knowledge base for context"""
        knowledge = {
            'ifrs9_overview': """
            IFRS 9 Financial Instruments requires banks to recognize Expected Credit Losses (ECL) 
            using a three-stage impairment model:
            - Stage 1: Performing loans (12-month ECL)
            - Stage 2: Underperforming loans (Lifetime ECL)
            - Stage 3: Credit-impaired loans (Lifetime ECL)
            
            ECL = PD × LGD × EAD
            """,
            
            'basel3_overview': """
            Basel III Capital Requirements:
            - CET1 Ratio: Minimum 4.5% (Common Equity Tier 1 / RWA)
            - Tier 1 Ratio: Minimum 6.0%
            - Total Capital Ratio: Minimum 8.0%
            
            RWA = Exposure × Risk Weight × Credit Adjustment
            """,
            
            'stress_testing': """
            Stress Testing Framework:
            - Baseline: Normal economic conditions (PD multiplier: 1.0x)
            - Adverse: Moderate recession (PD multiplier: 1.8x)
            - Severe: Deep recession (PD multiplier: 3.0x)
            """
        }
        return knowledge
    
    def search_internet(self, query):
        """
        Search internet for real-time information using DuckDuckGo
        
        Args:
            query: Search query string
            
        Returns:
            String with search results or None if failed
        """
        try:
            ddgs = DDGS()
            results = ddgs.text(query, max_results=5)
            
            if results:
                search_context = "\n\n".join([
                    f"**Source {i+1}: {r['title']}**\n{r['body']}\nURL: {r['href']}" 
                    for i, r in enumerate(results)
                ])
                return search_context
            return None
        except Exception as e:
            print(f"Internet search failed: {e}")
            return None
    
    def is_regulatory_question(self, query):
        """Check if question is about banking regulations"""
        regulatory_keywords = [
            'ifrs', 'basel', 'stress', 'test', 'capital', 'ecl', 'pd', 'lgd',
            'cet1', 'tier 1', 'rwa', 'stage', 'impairment', 'provision',
            'regulatory', 'compliance', 'icaap', 'banking', 'risk', 'default',
            'credit', 'loan', 'exposure', 'ratio', 'buffer'
        ]
        query_lower = query.lower()
        return any(keyword in query_lower for keyword in regulatory_keywords)
    
    def get_response(self, query, use_internet=True):
        """
        Generate response using Groq API with internet search
        
        FIXED: Now properly searches internet for non-regulatory questions
        
        Args:
            query: User question
            use_internet: Whether to search internet (default: True)
        """
        
        # If no API key, fall back to knowledge base
        if not self.client:
            return self._fallback_response(query)
        
        try:
            # Determine if we need internet search
            is_regulatory = self.is_regulatory_question(query)
            
            # Build context
            context = ""
            internet_results = ""
            
            if is_regulatory:
                # Use knowledge base for regulatory questions
                context = f"""
You are an expert in banking risk management and regulatory compliance.
Use this knowledge base to answer accurately:

{self.knowledge_base['ifrs9_overview']}
{self.knowledge_base['basel3_overview']}
{self.knowledge_base['stress_testing']}

Provide clear, accurate answers with specific examples where relevant.
                """
            else:
                # ALWAYS search internet for non-regulatory questions
                if use_internet:
                    search_query = query
                    # Add "latest" or "news" for current events
                    if any(word in query.lower() for word in ['latest', 'news', 'recent', 'current', 'today']):
                        search_query = f"{query} latest news"
                    
                    internet_results = self.search_internet(search_query)
                    
                    if internet_results:
                        context = f"""
You have access to real-time internet search results. Use them to answer the question.

INTERNET SEARCH RESULTS:
{internet_results}

Instructions:
- Use the search results to provide accurate, up-to-date information
- Cite sources when mentioning specific information
- Be conversational and helpful
- If search results are insufficient, say so honestly
                        """
                    else:
                        context = """
The internet search did not return results. Provide a helpful response based on your 
general knowledge, but acknowledge that you don't have real-time information.
                        """
            
            # Build messages for Groq
            messages = [
                {
                    "role": "system",
                    "content": f"""You are an intelligent AI assistant for a banking risk management platform.
                    
{context}

Guidelines:
- Be friendly, professional, and conversational
- Provide accurate, helpful information
- For regulatory questions, cite specific standards (IFRS 9, Basel III)
- For general questions with internet results, cite sources
- Keep responses concise but informative (4-6 sentences typical)
- If you don't know something, admit it honestly
- Use clear examples to illustrate complex concepts
                    """
                },
                {
                    "role": "user",
                    "content": query
                }
            ]
            
            # Call Groq API
            chat_completion = self.client.chat.completions.create(
                messages=messages,
                model="llama-3.3-70b-versatile",  # Groq's best model
                temperature=0.7,
                max_tokens=600,
                top_p=0.9
            )
            
            response = chat_completion.choices[0].message.content
            
            # Add source attribution if internet was used
            if not is_regulatory and internet_results:
                response += "\n\n*Source: Internet search results via DuckDuckGo*"
            
            return response
            
        except Exception as e:
            print(f"Groq API error: {e}")
            return self._fallback_response(query)
    
    def _fallback_response(self, query):
        """Fallback response when API is unavailable"""
        query_lower = query.lower()
        
        # Greetings
        if any(word in query_lower for word in ['hello', 'hi', 'hey', 'greetings']):
            return """
**Hello! 👋**

I'm your AI regulatory assistant for banking risk management. I can help you with:

📋 **IFRS 9:** Stage classification, ECL calculations, impairment provisions
🏛️ **Basel III:** Capital ratios, RWA, regulatory compliance
🧪 **Stress Testing:** Economic scenarios, capital impact analysis
🌐 **General Questions:** Latest banking news, financial updates

Ask me anything about banking regulations or risk management!
            """
        
        # IFRS 9 questions
        elif 'ifrs' in query_lower or 'stage' in query_lower:
            if 'stage 2' in query_lower:
                return """
**IFRS 9 Stage 2 Classification**

Stage 2 loans are those that have experienced a **Significant Increase in Credit Risk (SICR)** 
since origination but are not yet credit-impaired.

**Key Triggers:**
- PD has doubled or exceeds 5%
- 30+ days past due (backstop rule)
- Credit score dropped >50 points
- Watchlist or forbearance status

**Accounting Treatment:**
- Recognize **Lifetime ECL** (not just 12-month)
- Interest income still on gross carrying amount
- Enhanced monitoring required

**Example:** A loan with PD increasing from 2% to 6% moves to Stage 2, 
triggering higher provisions.
                """
            else:
                return self.knowledge_base['ifrs9_overview']
        
        # Basel III questions
        elif 'basel' in query_lower or 'cet1' in query_lower or 'capital' in query_lower:
            return """
**Basel III Capital Framework**

Basel III requires banks to maintain minimum capital ratios:

**CET1 (Common Equity Tier 1):** Minimum 4.5%
- Highest quality capital (common shares, retained earnings)
- Must absorb losses while bank remains going concern

**Tier 1 Capital:** Minimum 6.0%
- CET1 + Additional Tier 1 (perpetual preferred shares)

**Total Capital:** Minimum 8.0%
- Tier 1 + Tier 2 capital (subordinated debt)

**Plus Buffers:**
- Capital Conservation Buffer: 2.5%
- Countercyclical Buffer: 0-2.5%
- Systemic Risk Buffer: 0-3.5% for SIFIs

The platform calculates these ratios in real-time based on your portfolio's Risk Weighted Assets (RWA).
            """
        
        # News/latest questions
        elif any(word in query_lower for word in ['news', 'latest', 'recent', 'current']):
            return """
I don't have access to real-time news without the Groq API configured. However, I can suggest:

**Where to find latest banking news:**
- Bloomberg: https://www.bloomberg.com/markets/sectors/financials
- Reuters: https://www.reuters.com/business/finance/
- Financial Times: https://www.ft.com/banks
- The Wall Street Journal: Banking & Finance section

**Recent trends in banking (general knowledge):**
- Increased focus on climate risk in stress testing
- Digital transformation and fintech competition
- Rising interest rates impacting loan portfolios
- Regulatory focus on operational resilience

For real-time updates, please configure the Groq API key in the .env file.
            """
        
        else:
            return """
I can help you with questions about **IFRS 9**, **Basel III**, and **stress testing**.

**Try asking:**
- "What is IFRS 9 Stage 2?"
- "Explain Basel III CET1 ratio"
- "How does stress testing work?"
- "What's the latest news in banking?" (requires API)

**Note:** To enable internet search and advanced AI features, 
make sure the GROQ_API_KEY is set in your .env file.
            """
    
    def generate_icaap_summary(self, portfolio_data, ifrs9_results, basel_results):
        """Generate automated ICAAP report using AI"""
        
        if not self.client:
            return self._generate_template_icaap(portfolio_data, ifrs9_results, basel_results)
        
        try:
            prompt = f"""
Generate a professional ICAAP (Internal Capital Adequacy Assessment Process) 
executive summary based on this data:

**Portfolio Metrics:**
- Total Loans: {len(portfolio_data):,}
- Total Exposure: ${portfolio_data['exposure_amount'].sum()/1e6:.1f}M
- Average PD: {portfolio_data['PD'].mean():.2%}

**IFRS 9 Staging:**
- Stage 1: {ifrs9_results['stage_1_count']:,} loans
- Stage 2: {ifrs9_results['stage_2_count']:,} loans
- Stage 3: {ifrs9_results['stage_3_count']:,} loans
- Total ECL: ${ifrs9_results['total_ecl']/1e6:.2f}M

**Basel III Capital:**
- CET1 Ratio: {basel_results['cet1_ratio']:.2%}
- RWA: ${basel_results['total_rwa']/1e6:.1f}M
- Status: {'Compliant' if basel_results['cet1_compliant'] else 'Non-Compliant'}

Create a concise executive summary (5-7 paragraphs) covering:
1. Capital position overview
2. Risk profile assessment
3. IFRS 9 staging analysis
4. Stress testing insights
5. Management recommendations
            """
            
            messages = [
                {"role": "system", "content": "You are a senior banking risk analyst writing ICAAP reports."},
                {"role": "user", "content": prompt}
            ]
            
            response = self.client.chat.completions.create(
                messages=messages,
                model="llama-3.3-70b-versatile",
                temperature=0.5,
                max_tokens=1000
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            print(f"ICAAP generation error: {e}")
            return self._generate_template_icaap(portfolio_data, ifrs9_results, basel_results)
    
    def _generate_template_icaap(self, portfolio_data, ifrs9_results, basel_results):
        """Template-based ICAAP report"""
        from datetime import datetime
        
        return f"""
# ICAAP Executive Summary
**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}

## Capital Position Overview
The bank maintains a CET1 ratio of {basel_results['cet1_ratio']:.2%}, {'well above' if basel_results['cet1_ratio'] > 0.07 else 'above'} 
the regulatory minimum of 4.5%. Total Risk Weighted Assets stand at ${basel_results['total_rwa']/1e6:.1f}M, 
reflecting the current risk profile of the portfolio.

## Portfolio Risk Profile
The portfolio comprises {len(portfolio_data):,} loans with total exposure of ${portfolio_data['exposure_amount'].sum()/1e6:.1f}M. 
Average probability of default is {portfolio_data['PD'].mean():.2%}, indicating {'elevated' if portfolio_data['PD'].mean() > 0.05 else 'moderate'} 
credit risk across the portfolio.

## IFRS 9 Staging Analysis
- **Stage 1 (Performing):** {ifrs9_results['stage_1_count']:,} loans ({ifrs9_results['stage_1_count']/len(portfolio_data)*100:.1f}%)
- **Stage 2 (Underperforming):** {ifrs9_results['stage_2_count']:,} loans ({ifrs9_results['stage_2_count']/len(portfolio_data)*100:.1f}%)
- **Stage 3 (Credit-Impaired):** {ifrs9_results['stage_3_count']:,} loans ({ifrs9_results['stage_3_count']/len(portfolio_data)*100:.1f}%)

Total ECL provisions amount to ${ifrs9_results['total_ecl']/1e6:.2f}M, representing {ifrs9_results['ecl_coverage_ratio']:.2%} 
of total exposure.

## Management Recommendations
1. Continue monitoring Stage 2 loans for potential deterioration
2. Maintain capital buffers above regulatory minimums
3. Enhance credit risk monitoring systems
4. Review stress testing assumptions quarterly

---
*This report is generated for internal management purposes only.*
        """