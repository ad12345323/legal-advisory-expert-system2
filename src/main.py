"""
Legal Advisory Expert System - Streamlit Frontend
================================================

Main application interface for the Legal Advisory Expert System.
Provides interactive web interface for legal consultations, document analysis,
and knowledge base management.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import uuid
from pathlib import Path
import sys
import json
from typing import List, Dict, Any

# Add src directory to path for imports
sys.path.append(str(Path(__file__).parent))

from knowledge_base import KnowledgeBase, LegalRule, LegalFact, LegalCase
from inference_engine import InferenceEngine, UserQuery, QueryProcessor
from document_processor import DocumentProcessor

# Page configuration
st.set_page_config(
    page_title="Legal Advisory Expert System",
    page_icon="./favicon.png",  # Simple scale of justice symbol
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
.main-header {
    font-size: 2.5rem;
    color: #1e3d59;
    text-align: center;
    padding: 1rem 0;
    border-bottom: 2px solid #1e3d59;
    margin-bottom: 2rem;
}

.section-header {
    font-size: 1.8rem;
    color: #2c5282;
    margin-top: 2rem;
    margin-bottom: 1rem;
    border-left: 4px solid #2c5282;
    padding-left: 1rem;
}

.advice-box {
    background-color: #f7fafc;
    border: 1px solid #e2e8f0;
    border-radius: 8px;
    padding: 1.5rem;
    margin: 1rem 0;
}

.warning-box {
    background-color: #4e1818;
    border: 1px solid #feb2b2;
    border-radius: 8px;
    padding: 1rem;
    margin: 1rem 0;
}

.success-box {
    background-color: #c6f6d5;
    border: 1px solid #9ae6b4;
    border-radius: 8px;
    padding: 1rem;
    margin: 1rem 0;
}

.info-box {
    background-color: #bee3f8;
    border: 1px solid #90cdf4;
    border-radius: 8px;
    padding: 1rem;
    margin: 1rem 0;
}
</style>
""", unsafe_allow_html=True)


class LegalAdvisoryApp:
    """Main application class for the Legal Advisory Expert System."""
    
    def __init__(self):
        self.init_session_state()
        self.kb = self.load_knowledge_base()
        self.inference_engine = InferenceEngine(self.kb)
        self.document_processor = DocumentProcessor()
    
    def init_session_state(self):
        """Initialize session state variables."""
        if 'chat_history' not in st.session_state:
            st.session_state.chat_history = []
        if 'current_query' not in st.session_state:
            st.session_state.current_query = None
        if 'analysis_results' not in st.session_state:
            st.session_state.analysis_results = []
    
    def load_knowledge_base(self):
        """Load or initialize the knowledge base."""
        try:
            kb = KnowledgeBase("data/legal_kb.db")
            # Load sample data if the database is empty
            stats = kb.get_statistics()
            if stats.get('total_rules', 0) == 0:
                self.load_sample_knowledge(kb)
            return kb
        except Exception as e:
            st.error(f"Error loading knowledge base: {e}")
            return KnowledgeBase("data/legal_kb.db")
    
    def load_sample_knowledge(self, kb: KnowledgeBase):
        """Load sample legal knowledge into the database."""
        # This will be populated with sample data
        pass
    
    def run(self):
        """Main application runner."""
        self.render_header()
        self.render_sidebar()
        
        # Main content area
        page = st.session_state.get('current_page', 'Legal Consultation')
        
        if page == 'Legal Consultation':
            self.render_consultation_page()
        elif page == 'Rule-Based Expert System':
            self.render_rule_based_expert_page()
        elif page == 'Document Analysis':
            self.render_document_analysis_page()
        elif page == 'Knowledge Base':
            self.render_knowledge_base_page()
        elif page == 'Case Research':
            self.render_case_research_page()
        elif page == 'System Analytics':
            self.render_analytics_page()
    
    def render_header(self):
        """Render the main application header."""
        st.markdown('<h1 class="main-header">⚖ Legal Advisory Expert System</h1>', 
                   unsafe_allow_html=True)
        
        # Display disclaimer
        st.markdown("""
        <div class="warning-box">
        <strong>⚠ Legal Disclaimer:</strong> This system provides general legal information 
        for educational purposes only and does not constitute legal advice. Please consult 
        with a qualified attorney for specific legal guidance.
        </div>
        """, unsafe_allow_html=True)
    
    def render_sidebar(self):
        """Render the application sidebar."""
        with st.sidebar:
            # st.image("https://via.placeholder.com/200x100/1e3d59/ffffff?text=Legal+AI", 
            #         use_column_width=True)
            
            st.markdown("### Navigation")
            pages = [
                'Legal Consultation',
                'Rule-Based Expert System',
                'Document Analysis', 
                'Knowledge Base',
                'Case Research',
                'System Analytics'
            ]
            
            current_page = st.radio("Go to:", pages, key="current_page")
            
            st.markdown("---")
            
            # Quick stats
            if hasattr(self, 'kb'):
                stats = self.kb.get_statistics()
                st.markdown("### Knowledge Base Stats")
                st.metric("Total Rules", stats.get('total_rules', 0))
                st.metric("Total Cases", stats.get('total_cases', 0))
                st.metric("Total Facts", stats.get('total_facts', 0))
            
            st.markdown("---")
            st.markdown("### About")
            st.info("""
            This Legal Advisory Expert System uses AI-powered reasoning 
            to provide legal guidance based on established rules, 
            precedents, and case law.
            """)
    
    def render_consultation_page(self):
        """Render the legal consultation page."""
        st.markdown('<h2 class="section-header">  Legal Consultation</h2>', 
                   unsafe_allow_html=True)
        
        # Quick Search Section
        self.render_quick_search_section()
        
        st.markdown("---")
        
        # Two-column layout
        col1, col2 = st.columns([2, 1])
        
        with col1:
            self.render_consultation_form()
        
        with col2:
            self.render_consultation_history()
    
    def render_quick_search_section(self):
        """Render quick search section with pre-filled scenarios."""
        st.markdown("### Quick Start - Common Legal Scenarios")
        
        # Show which scenario is currently loaded
        current_scenario = st.session_state.get('quick_scenario')
        if current_scenario:
            scenario_names = {
                "contract_breach": "Contract Breach",
                "car_accident": "Car Accident",
                "wrongful_termination": "Wrongful Termination",
                "landlord_dispute": "Landlord Dispute",
                "child_custody": "Child Custody",
                "dui_charge": "DUI Charge",
                "debt_collection": "Debt Collection",
                "medical_malpractice": "Medical Malpractice"
            }
            st.success(f"Loaded: **{scenario_names.get(current_scenario, 'Unknown')}** - Form auto-filled below")
        else:
            st.info("Click any scenario button to instantly fill the form with a realistic legal case")
        
        # First row of scenarios
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            if st.button("Contract\nBreach", use_container_width=True, key="btn_contract"):
                st.session_state.quick_scenario = "contract_breach"
                st.rerun()
        
        with col2:
            if st.button("Car\nAccident", use_container_width=True, key="btn_car"):
                st.session_state.quick_scenario = "car_accident"
                st.rerun()
        
        with col3:
            if st.button("Wrongful\nTermination", use_container_width=True, key="btn_termination"):
                st.session_state.quick_scenario = "wrongful_termination"
                st.rerun()
        
        with col4:
            if st.button("Landlord\nDispute", use_container_width=True, key="btn_landlord"):
                st.session_state.quick_scenario = "landlord_dispute"
                st.rerun()
        
        # Second row of scenarios
        col5, col6, col7, col8 = st.columns(4)
        
        with col5:
            if st.button("Child\nCustody", use_container_width=True, key="btn_custody"):
                st.session_state.quick_scenario = "child_custody"
                st.rerun()
        
        with col6:
            if st.button("DUI\nCharge", use_container_width=True, key="btn_dui"):
                st.session_state.quick_scenario = "dui_charge"
                st.rerun()
        
        with col7:
            if st.button("Debt\nCollection", use_container_width=True, key="btn_debt"):
                st.session_state.quick_scenario = "debt_collection"
                st.rerun()
        
        with col8:
            if st.button("Clear Form", use_container_width=True, type="secondary", key="btn_clear"):
                st.session_state.quick_scenario = None
                st.rerun()
        
        # Clear button in a separate row
        # col_clear1, col_clear2, col_clear3 = st.columns([1, 1, 2])
        # with col_clear2:
        #     if st.button("Clear Form", use_container_width=True, type="secondary", key="btn_clear"):
        #         st.session_state.quick_scenario = None
        #         st.rerun()
    
    def get_quick_scenario_data(self):
        """Get pre-filled data for quick scenarios."""
        scenarios = {
            "contract_breach": {
                "question": "I signed a contract with a vendor to deliver 500 custom widgets by December 1st for my business. I paid a 50% deposit upfront. The delivery date has passed by two weeks, and they haven't delivered anything yet. They're not responding to my calls or emails. I have customers waiting for these products and I'm losing money every day. What are my legal options?",
                "domain": "contract",
                "jurisdiction": "State - California",
                "facts": [
                    "Written contract signed with specific delivery date of December 1st",
                    "Paid 50% deposit ($15,000) upfront",
                    "Vendor has not delivered any products and delivery is 2 weeks overdue"
                ]
            },
            "car_accident": {
                "question": "I was rear-ended at a red light by another driver who was texting. The police came and issued them a citation. I went to the hospital the next day with neck and back pain. The other driver's insurance company is offering me $2,000, but my medical bills are already $5,000 and I missed a week of work. Should I accept their offer or do I need a lawyer?",
                "domain": "tort",
                "jurisdiction": "State - Texas",
                "facts": [
                    "Other driver was at fault (texting while driving) and received a police citation",
                    "Medical bills total $5,000 for neck and back injuries",
                    "Insurance company's settlement offer is only $2,000"
                ]
            },
            "wrongful_termination": {
                "question": "I was fired from my job yesterday after working there for 5 years. Last month, I reported safety violations to OSHA because my manager was ignoring dangerous conditions. Two weeks ago, my manager started writing me up for minor issues that were never problems before. Yesterday, they fired me saying my 'performance wasn't meeting expectations.' I never had any negative reviews until I reported the safety issues. Do I have a case?",
                "domain": "employment",
                "jurisdiction": "State - New York",
                "facts": [
                    "Reported safety violations to OSHA one month ago",
                    "Manager began documenting minor issues only after OSHA report",
                    "Terminated after 5 years with previously good performance reviews"
                ]
            },
            "landlord_dispute": {
                "question": "My landlord is refusing to fix a broken heating system in my apartment. It's been broken for 3 weeks and temperatures are below freezing at night. I've sent multiple written requests and even called the city inspector who cited code violations. Now my landlord is threatening to evict me if I 'keep causing problems.' I've paid rent on time every month. Can he evict me for reporting code violations?",
                "domain": "property",
                "jurisdiction": "State - New York",
                "facts": [
                    "Heating system broken for 3 weeks during winter",
                    "City inspector confirmed code violations",
                    "Landlord threatening retaliatory eviction after complaint"
                ]
            },
            "child_custody": {
                "question": "I'm going through a divorce and we can't agree on custody of our two children (ages 7 and 10). My ex-spouse wants sole custody but I've always been actively involved in the kids' lives - coaching their sports, helping with homework, attending school events. My ex recently moved in with a new partner who has a history of substance abuse. I'm worried about my children's safety. What factors will the court consider?",
                "domain": "family",
                "jurisdiction": "State - California",
                "facts": [
                    "Two children ages 7 and 10 years old",
                    "Both parents actively involved in children's lives historically",
                    "Ex-spouse's new partner has documented substance abuse history"
                ]
            },
            "dui_charge": {
                "question": "I was pulled over at a DUI checkpoint last weekend. The officer said I failed the field sobriety test and arrested me. I had two beers earlier in the evening but didn't feel impaired. They took me to the station for a breathalyzer which showed 0.09% (just over the 0.08% limit). This is my first offense and I have no criminal record. I'm scared about losing my driver's license for my job. What should I expect?",
                "domain": "criminal",
                "jurisdiction": "State - Florida",
                "facts": [
                    "Stopped at DUI checkpoint, not for reckless driving",
                    "Breathalyzer result was 0.09% (marginally over 0.08% limit)",
                    "First offense with no prior criminal record"
                ]
            },
            "debt_collection": {
                "question": "A debt collector has been calling me 8-10 times per day about a credit card debt from 7 years ago. They call my cell phone, my work phone, and have even contacted my elderly mother. They threatened to garnish my wages and 'ruin my life' if I don't pay immediately. I don't even remember this debt and never received any written notice about it. Can they do this? Is there a time limit on collecting old debts?",
                "domain": "civil",
                "jurisdiction": "Federal",
                "facts": [
                    "Debt is allegedly 7 years old with no written documentation",
                    "Collector calling 8-10 times daily and contacting family members",
                    "Collector making threats about wage garnishment"
                ]
            },
            "medical_malpractice": {
                "question": "I went to the hospital for a routine appendectomy. During surgery, the surgeon accidentally punctured my intestine, which wasn't discovered until 3 days later. I developed a severe infection and had to have emergency surgery. I was in the hospital for 2 weeks instead of 2 days, and now have permanent complications. I've been unable to work for 3 months. Multiple doctors have told me this type of error should never happen. Do I have a medical malpractice case?",
                "domain": "tort",
                "jurisdiction": "State - California",
                "facts": [
                    "Surgeon punctured intestine during routine appendectomy (never should occur)",
                    "Error not discovered for 3 days resulting in severe infection requiring emergency surgery",
                    "Extended hospitalization (2 weeks vs 2 days) and permanent complications with 3 months lost work"
                ]
            }
        }
        
        scenario = st.session_state.get('quick_scenario')
        if scenario and scenario in scenarios:
            return scenarios[scenario]
        return None
    
    def render_consultation_form(self):
        """Render the consultation form."""
        st.markdown("### Ask Your Legal Question")
        
        # Get quick scenario data if available
        scenario_data = self.get_quick_scenario_data()
        
        # Set default values based on scenario
        default_question = scenario_data['question'] if scenario_data else ""
        default_domain_index = 0
        default_jurisdiction_index = 0
        default_fact_1 = ""
        default_fact_2 = ""
        default_fact_3 = ""
        
        if scenario_data:
            domains = ["general", "contract", "tort", "criminal", "family", 
                      "employment", "property", "civil"]
            if scenario_data['domain'] in domains:
                default_domain_index = domains.index(scenario_data['domain'])
            
            jurisdictions = ["Federal", "State - California", "State - New York", 
                           "State - Texas", "State - Florida", "Other"]
            if scenario_data['jurisdiction'] in jurisdictions:
                default_jurisdiction_index = jurisdictions.index(scenario_data['jurisdiction'])
            
            # Set facts
            facts_list = scenario_data.get('facts', [])
            default_fact_1 = facts_list[0] if len(facts_list) > 0 else ""
            default_fact_2 = facts_list[1] if len(facts_list) > 1 else ""
            default_fact_3 = facts_list[2] if len(facts_list) > 2 else ""
        
        with st.form("legal_query_form", clear_on_submit=False):
            # Main question
            question = st.text_area(
                "Describe your legal situation:",
                value=default_question,
                height=150,
                placeholder="Please describe your legal issue in detail...",
                help="Provide as much context as possible about your legal situation"
            )
            
            # Additional details
            col1, col2 = st.columns(2)
            
            with col1:
                domain = st.selectbox(
                    "Legal Domain:",
                    ["general", "contract", "tort", "criminal", "family", 
                     "employment", "property", "civil"],
                    index=default_domain_index,
                    help="Select the area of law most relevant to your issue"
                )
            
            with col2:
                jurisdiction = st.selectbox(
                    "Jurisdiction:",
                    ["Federal", "State - California", "State - New York", 
                     "State - Texas", "State - Florida", "Other"],
                    index=default_jurisdiction_index,
                    help="Where did this legal issue occur?"
                )
            
            # Facts section with better layout
            st.markdown("#### Key Facts")
            st.caption("List the most important facts about your situation")
            
            fact_1 = st.text_input(
                "Fact 1:", 
                value=default_fact_1, 
                key="fact_0",
                placeholder="Enter the first key fact..."
            )
            
            fact_2 = st.text_input(
                "Fact 2:", 
                value=default_fact_2, 
                key="fact_1",
                placeholder="Enter the second key fact..."
            )
            
            fact_3 = st.text_input(
                "Fact 3:", 
                value=default_fact_3, 
                key="fact_2",
                placeholder="Enter the third key fact..."
            )
            
            # Collect non-empty facts
            facts = [f for f in [fact_1, fact_2, fact_3] if f.strip()]
            
            # Submit button with better styling
            col_btn1, col_btn2, col_btn3 = st.columns([1, 2, 1])
            with col_btn2:
                submitted = st.form_submit_button(
                    "Get Legal Advice", 
                    type="primary",
                    use_container_width=True
                )
            
            if submitted:
                if question.strip():
                    # Clear the scenario after submission
                    if 'quick_scenario' in st.session_state:
                        del st.session_state.quick_scenario
                    self.process_legal_query(question, facts, domain, jurisdiction)
                else:
                    st.error("Please describe your legal situation before submitting.")
    
    def process_legal_query(self, question: str, facts: List[str], 
                           domain: str, jurisdiction: str):
        """Process the user's legal query."""
        with st.spinner("Analyzing your legal question..."):
            try:
                # Create user query
                query_id = str(uuid.uuid4())
                keywords = QueryProcessor.extract_keywords(question)
                if not facts:
                    facts = QueryProcessor.extract_facts_from_text(question)
                
                user_query = UserQuery(
                    query_id=query_id,
                    question=question,
                    facts=facts,
                    domain=domain,
                    keywords=keywords,
                    user_context={'jurisdiction': jurisdiction}
                )
                
                # Get advice from inference engine
                advice = self.inference_engine.process_query(user_query)
                
                # Store in session state
                st.session_state.current_query = user_query
                st.session_state.chat_history.append({
                    'timestamp': datetime.now(),
                    'query': user_query,
                    'advice': advice
                })
                
                # Display results
                self.display_legal_advice(advice)
                
            except Exception as e:
                st.error(f"Error processing query: {e}")
    
    def display_legal_advice(self, advice):
        """Display the legal advice results."""
        st.markdown("###  Legal Analysis Results")
        
        # Main advice
        # st.markdown('<div class="advice-box">', unsafe_allow_html=True)
        st.markdown(f"**Legal Advice (Confidence: {advice.confidence:.1%}):**")
        st.write(advice.advice)
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Expandable sections
        with st.expander(" Detailed Reasoning", expanded=False):
            for i, reason in enumerate(advice.reasoning, 1):
                st.write(f"{i}. {reason}")
        
        with st.expander(" Applicable Rules", expanded=False):
            if advice.applicable_rules:
                for rule in advice.applicable_rules:
                    st.write(f"**{rule.name}** ({rule.domain})")
                    st.write(f"Conclusion: {rule.conclusion}")
                    st.write(f"Confidence: {rule.confidence:.1%}")
                    st.write("---")
            else:
                st.info("No specific rules found applicable to this situation.")
        
        with st.expander(" Relevant Cases", expanded=False):
            if advice.relevant_cases:
                for case in advice.relevant_cases[:3]:
                    st.write(f"**{case.title}** ({case.year})")
                    st.write(f"Court: {case.court}")
                    st.write(f"Holding: {case.holding}")
                    st.write("---")
            else:
                st.info("No directly relevant cases found.")
        
        with st.expander(" Recommendations", expanded=True):
            for rec in advice.recommendations:
                st.write(f"• {rec}")
        
        with st.expander(" Next Steps", expanded=False):
            for step in advice.next_steps:
                st.write(f"• {step}")
        
        # Disclaimers
        with st.expander(" Important Disclaimers"):
            for disclaimer in advice.disclaimers:
                st.warning(disclaimer)
    
    def render_consultation_history(self):
        """Render the consultation history sidebar."""
        st.markdown("###  Recent Consultations")
        
        if st.session_state.chat_history:
            for i, chat in enumerate(reversed(st.session_state.chat_history[-5:])):
                with st.expander(f"Query {len(st.session_state.chat_history) - i}"):
                    st.write(f"**Question:** {chat['query'].question[:100]}...")
                    st.write(f"**Domain:** {chat['query'].domain}")
                    st.write(f"**Confidence:** {chat['advice'].confidence:.1%}")
                    st.write(f"**Time:** {chat['timestamp'].strftime('%H:%M:%S')}")
        else:
            st.info("No recent consultations.")
    
    def render_rule_based_expert_page(self):
        """Render the rule-based expert system page using if-else logic."""
        st.markdown('<h2 class="section-header">Rule-Based Expert System</h2>', 
                   unsafe_allow_html=True)
        
        st.info("""
        **About This System:** This page uses traditional if-else rule-based logic to provide 
        legal guidance. Answer the questions below, and the system will apply predefined rules 
        to determine applicable laws and provide recommendations.
        """)
        
        # Select legal domain
        st.markdown("### Step 1: Select Legal Domain")
        domain = st.selectbox(
            "What type of legal issue do you have?",
            ["Contract Law", "Tort Law", "Criminal Law", "Employment Law", 
             "Property Law", "Family Law"],
            key="expert_domain"
        )
        
        st.markdown("---")
        
        # Domain-specific questions and logic
        if domain == "Contract Law":
            self.contract_law_expert()
        elif domain == "Tort Law":
            self.tort_law_expert()
        elif domain == "Criminal Law":
            self.criminal_law_expert()
        elif domain == "Employment Law":
            self.employment_law_expert()
        elif domain == "Property Law":
            self.property_law_expert()
        elif domain == "Family Law":
            self.family_law_expert()
    
    def contract_law_expert(self):
        """Contract law expert system using if-else rules."""
        st.markdown("### Step 2: Contract Law Questions")
        
        col1, col2 = st.columns(2)
        
        with col1:
            has_offer = st.radio("Was there a clear offer made?", ["Yes", "No"], key="offer")
            has_acceptance = st.radio("Was the offer accepted?", ["Yes", "No"], key="acceptance")
            has_consideration = st.radio("Was there consideration (value exchanged)?", 
                                        ["Yes", "No"], key="consideration")
        
        with col2:
            has_capacity = st.radio("Did both parties have legal capacity?", 
                                   ["Yes", "No"], key="capacity")
            has_breach = st.radio("Has there been a breach of contract?", 
                                 ["Yes", "No", "Unsure"], key="breach")
            breach_material = st.radio("If breached, was it material (significant)?", 
                                      ["Yes", "No", "N/A"], key="material")
        
        if st.button("Analyze Contract Situation", type="primary", use_container_width=True):
            st.markdown("---")
            st.markdown("### Analysis Results")
            
            # Apply if-else rules
            if has_offer == "Yes" and has_acceptance == "Yes" and has_consideration == "Yes" and has_capacity == "Yes":
                st.success("**Valid Contract Exists**")
                st.write("""
                Based on your responses, a valid contract appears to exist because:
                - ✓ There was a clear offer
                - ✓ The offer was accepted
                - ✓ Consideration was exchanged
                - ✓ Both parties had legal capacity
                """)
                
                # Check for breach
                if has_breach == "Yes":
                    if breach_material == "Yes":
                        st.error("**Material Breach Detected**")
                        st.write("""
                        **Legal Consequences:**
                        - The non-breaching party may terminate the contract
                        - Damages may be recoverable
                        - Specific performance may be available
                        
                        **Recommended Actions:**
                        1. Document all evidence of the breach
                        2. Send formal notice of breach
                        3. Calculate damages incurred
                        4. Consider mediation or arbitration
                        5. Consult with a contract attorney
                        
                        **Relevant Law:** Restatement (Second) of Contracts § 241
                        """)
                    else:
                        st.warning("**Minor Breach Detected**")
                        st.write("""
                        **Legal Consequences:**
                        - Contract remains in force
                        - Damages limited to actual losses from breach
                        - Cannot terminate the contract
                        
                        **Recommended Actions:**
                        1. Document the breach
                        2. Notify the other party
                        3. Seek to cure the breach
                        4. Calculate actual damages
                        """)
                elif has_breach == "No":
                    st.info("**Contract Performing Normally**")
                    st.write("""
                    The contract appears to be performing as expected. Continue to:
                    - Monitor performance obligations
                    - Maintain proper documentation
                    - Communicate with the other party
                    """)
                
            else:
                st.warning("**Contract May Not Be Valid**")
                st.write("**Issues Identified:**")
                
                if has_offer == "No":
                    st.write("- No clear offer was made")
                    st.info("**Required:** A contract requires a definite offer with specific terms")
                
                if has_acceptance == "No":
                    st.write("- No offer was not properly accepted")
                    st.info("**Required:** Acceptance must be unequivocal and communicated")
                
                if has_consideration == "No":
                    st.write("- No consideration exchanged")
                    st.info("**Required:** Both parties must exchange something of value")
                
                if has_capacity == "No":
                    st.write("- Legal capacity issue")
                    st.info("**Issue:** Minors, mentally incapacitated persons, or intoxicated individuals may lack capacity")
                
                st.write("""
                **Recommendation:** Without all essential elements, the agreement may not be 
                legally enforceable. Consult with an attorney to review your specific situation.
                """)
    
    def tort_law_expert(self):
        """Tort law expert system using if-else rules."""
        st.markdown("### Step 2: Tort Law Questions")
        
        col1, col2 = st.columns(2)
        
        with col1:
            has_duty = st.radio("Did the defendant owe you a duty of care?", 
                               ["Yes", "No", "Unsure"], key="duty")
            breached_duty = st.radio("Did they breach that duty?", 
                                    ["Yes", "No", "Unsure"], key="duty_breach")
            reasonable_person = st.radio("Would a reasonable person have acted differently?", 
                                        ["Yes", "No", "Unsure"], key="reasonable")
        
        with col2:
            caused_injury = st.radio("Did their actions cause your injury?", 
                                    ["Yes", "No", "Unsure"], key="causation")
            suffered_damages = st.radio("Did you suffer actual damages?", 
                                       ["Yes", "No"], key="damages")
            damage_type = st.selectbox("Type of damages:", 
                                      ["Physical injury", "Property damage", "Economic loss", 
                                       "Emotional distress", "Multiple types"], key="damage_type")
        
        if st.button("Analyze Negligence Claim", type="primary", use_container_width=True):
            st.markdown("---")
            st.markdown("### Analysis Results")
            
            # Apply negligence rules
            if has_duty == "Yes" and breached_duty == "Yes" and caused_injury == "Yes" and suffered_damages == "Yes":
                st.success("**Potential Negligence Claim**")
                st.write("""
                Based on your responses, you may have a valid negligence claim:
                - ✓ Duty of care existed
                - ✓ Duty was breached
                - ✓ Breach caused your injury
                - ✓ You suffered damages
                """)
                
                if reasonable_person == "Yes":
                    st.write("""
                    **Strength of Claim:** Strong - A reasonable person would have acted differently
                    """)
                
                st.write(f"""
                **Damage Type:** {damage_type}
                
                **Next Steps:**
                1. Document all evidence (photos, witnesses, medical records)
                2. Preserve physical evidence
                3. Get medical treatment and keep records
                4. Do not discuss the case on social media
                5. Consult with a personal injury attorney
                6. Be aware of statute of limitations
                
                **Potential Remedies:**
                - Compensatory damages for actual losses
                - Medical expenses (past and future)
                - Lost wages
                - Pain and suffering
                - Property repair/replacement
                
                **Relevant Law:** Prosser and Keeton on Torts § 30
                """)
                
            else:
                st.warning("**Negligence Claim May Be Weak**")
                st.write("**Issues Identified:**")
                
                if has_duty != "Yes":
                    st.write("- Duty of care unclear or absent")
                    st.info("The defendant must have owed you a duty to exercise reasonable care")
                
                if breached_duty != "Yes":
                    st.write("- Breach of duty unclear")
                    st.info("Must show the defendant failed to meet the standard of care")
                
                if caused_injury != "Yes":
                    st.write("- Causation unclear")
                    st.info("Must prove the breach actually caused your injury (proximate cause)")
                
                if suffered_damages == "No":
                    st.write("- No damages")
                    st.info("Negligence requires actual harm or damages")
    
    def criminal_law_expert(self):
        """Criminal law expert system using if-else rules."""
        st.markdown("### Step 2: Criminal Law Questions")
        
        st.warning("""
        **Important:** If you are facing criminal charges, you should immediately consult 
        with a criminal defense attorney. This system provides general information only.
        """)
        
        col1, col2 = st.columns(2)
        
        with col1:
            situation = st.radio("Your situation:", 
                               ["Accused of a crime", "Victim of a crime", "Witness", "General inquiry"],
                               key="crim_situation")
            crime_type = st.selectbox("Type of alleged crime:", 
                                     ["Theft/Larceny", "Assault", "Drug-related", "DUI/DWI", 
                                      "Fraud", "Property crime", "Other"], key="crime_type")
        
        with col2:
            been_charged = st.radio("Have formal charges been filed?", 
                                   ["Yes", "No", "Unsure"], key="charged")
            arrested = st.radio("Has there been an arrest?", 
                              ["Yes", "No"], key="arrested")
        
        if st.button("Analyze Criminal Situation", type="primary", use_container_width=True):
            st.markdown("---")
            st.markdown("### Analysis Results")
            
            if situation == "Accused of a crime":
                st.error("Immediate Action Required")
                
                if arrested == "Yes" or been_charged == "Yes":
                    st.write("""
                    ### Critical Rights & Actions
                    
                    **Your Constitutional Rights:**
                    - ✓ Right to remain silent (5th Amendment)
                    - ✓ Right to an attorney (6th Amendment)
                    - ✓ Right to refuse searches (4th Amendment)
                    - ✓ Right to a fair trial
                    
                    **DO Immediately:**
                    1. **Remain silent** - Do not speak to police without an attorney
                    2. **Request an attorney** - Say "I want my lawyer"
                    3. **Do not consent to searches** without a warrant
                    4. **Document everything** - Write down what happened
                    5. **Do not discuss case** on social media or with others
                    
                    **DO NOT:**
                    - Talk to police without an attorney
                    - Try to explain your side to officers
                    - Consent to searches
                    - Sign anything without attorney review
                    - Post about the case online
                    """)
                    
                    if been_charged == "Yes":
                        st.write(f"""
                        **Charge Type:** {crime_type}
                        
                        **Immediate Steps:**
                        1. Contact a criminal defense attorney TODAY
                        2. Attend all court appearances
                        3. Follow all bail conditions
                        4. Gather any evidence or witnesses
                        5. Do not contact alleged victims
                        
                        **Relevant Law:** Miranda v. Arizona, 384 U.S. 436 (1966)
                        """)
                else:
                    st.write("""
                    **Under Investigation:**
                    - Contact a criminal defense attorney NOW
                    - Do not speak to investigators without your attorney
                    - Preserve all evidence
                    - Exercise your right to remain silent
                    """)
                    
            elif situation == "Victim of a crime":
                st.info("**As a Victim:**")
                st.write(f"""
                **Crime Type:** {crime_type}
                
                **Your Rights:**
                - Right to be informed about the case
                - Right to be present at proceedings
                - Right to be heard at sentencing
                - Right to restitution
                - Right to protection from the accused
                
                **Actions to Take:**
                1. Report the crime to police immediately
                2. Seek medical attention if injured
                3. Document everything (photos, journals)
                4. Preserve evidence
                5. Contact victim services
                6. Consider obtaining a protective order
                7. Keep records of all expenses related to the crime
                
                **Resources:**
                - Victim compensation programs
                - Counseling services
                - Legal advocacy services
                """)
    
    def employment_law_expert(self):
        """Employment law expert system using if-else rules."""
        st.markdown("### Step 2: Employment Law Questions")
        
        col1, col2 = st.columns(2)
        
        with col1:
            emp_status = st.radio("Employment status:", 
                                 ["Current employee", "Former employee", "Job applicant"],
                                 key="emp_status")
            has_contract = st.radio("Do you have an employment contract?", 
                                   ["Yes", "No", "Unsure"], key="emp_contract")
            issue_type = st.selectbox("Type of issue:", 
                                     ["Wrongful termination", "Discrimination", "Harassment", 
                                      "Wage/hour issues", "Benefits dispute", "Other"],
                                     key="issue_type")
        
        with col2:
            protected_class = st.radio("Related to protected characteristic?", 
                                      ["Yes", "No", "Unsure"], key="protected")
            if protected_class == "Yes":
                protected_type = st.multiselect("Which characteristic(s)?",
                                               ["Race", "Gender", "Age", "Religion", 
                                                "Disability", "National origin", "Pregnancy"],
                                               key="protected_type")
            
            documented = st.radio("Is the issue documented?", 
                                 ["Yes", "No"], key="documented")
        
        if st.button("Analyze Employment Issue", type="primary", use_container_width=True):
            st.markdown("---")
            st.markdown("### Analysis Results")
            
            st.write(f"**Issue Type:** {issue_type}")
            st.write(f"**Employment Status:** {emp_status}")
            
            if issue_type == "Wrongful termination":
                if has_contract == "Yes":
                    st.warning("Potential Contract Violation")
                    st.write("""
                    **With an employment contract:**
                    - Employer may need cause to terminate
                    - Review contract terms carefully
                    - Termination may violate contract
                    
                    **Actions:**
                    1. Review your employment contract
                    2. Document the termination circumstances
                    3. Consult with an employment attorney
                    4. Consider negotiating severance
                    """)
                else:
                    st.info("**At-Will Employment**")
                    st.write("""
                    **General Rule:** Employment is at-will (can be terminated anytime)
                    
                    **Exceptions:**
                    - Discrimination based on protected class
                    - Retaliation for protected activity
                    - Violation of public policy
                    - Implied contract
                    """)
                    
                    if protected_class == "Yes":
                        st.error("Potential Discrimination Claim")
                        st.write(f"""
                        **Protected Characteristic(s):** {', '.join(protected_type) if protected_class == "Yes" else "N/A"}
                        
                        **This may be illegal discrimination if termination was because of:**
                        - Race, color, national origin (Title VII)
                        - Sex, gender, pregnancy (Title VII)
                        - Religion (Title VII)
                        - Age 40+ (ADEA)
                        - Disability (ADA)
                        
                        **Immediate Actions:**
                        1. File EEOC charge within 180-300 days
                        2. Document everything
                        3. Gather witnesses
                        4. Preserve emails/communications
                        5. Consult employment attorney
                        
                        **Relevant Law:** Griggs v. Duke Power Co., 401 U.S. 424 (1971)
                        """)
                        
            elif issue_type == "Discrimination":
                if protected_class == "Yes":
                    st.error("Potential Discrimination")
                    st.write(f"""
                    **Protected Characteristic(s):** {', '.join(protected_type) if 'protected_type' in locals() else "N/A"}
                    
                    **Types of Discrimination:**
                    - Disparate treatment (intentional)
                    - Disparate impact (policy effects)
                    - Hostile work environment
                    - Retaliation
                    
                    **Actions:**
                    1. Report to HR/management (if safe)
                    2. Document all incidents
                    3. File EEOC charge (180-300 day deadline)
                    4. Preserve evidence
                    5. Consult employment attorney
                    """)
                    
            elif issue_type == "Wage/hour issues":
                st.warning("Wage and Hour Violation")
                st.write("""
                **Common Issues:**
                - Unpaid overtime
                - Misclassification (exempt vs. non-exempt)
                - Unpaid wages
                - Break violations
                - Tip violations
                
                **Your Rights:**
                - Minimum wage
                - Overtime pay (1.5x for hours over 40/week)
                - Meal and rest breaks
                - Final paycheck timing
                
                **Actions:**
                1. Calculate unpaid wages
                2. Gather pay stubs, time records
                3. File wage claim with labor department
                4. Contact department of labor
                5. Consider private attorney
                
                **Note:** May be entitled to back pay plus penalties
                """)
    
    def property_law_expert(self):
        """Property law expert system using if-else rules."""
        st.markdown("### Step 2: Property Law Questions")
        
        col1, col2 = st.columns(2)
        
        with col1:
            property_type = st.radio("Property type:", 
                                    ["Real estate (land/house)", "Personal property", "Rental property"],
                                    key="prop_type")
            issue_type = st.selectbox("Issue type:", 
                                     ["Purchase/sale", "Lease/rental", "Boundary dispute", 
                                      "Easement", "Title issue", "Eminent domain", "Other"],
                                     key="prop_issue")
        
        with col2:
            ownership_status = st.radio("Your status:", 
                                       ["Owner", "Buyer", "Seller", "Tenant", "Landlord"],
                                       key="ownership")
            has_documentation = st.radio("Do you have written agreements?", 
                                        ["Yes", "No"], key="prop_docs")
        
        if st.button("Analyze Property Issue", type="primary", use_container_width=True):
            st.markdown("---")
            st.markdown("### Analysis Results")
            
            st.write(f"**Property Type:** {property_type}")
            st.write(f"**Issue:** {issue_type}")
            st.write(f"**Your Status:** {ownership_status}")
            
            if issue_type == "Purchase/sale":
                st.info("**Real Estate Transaction**")
                st.write("""
                **Key Steps:**
                1. Title search and title insurance
                2. Property inspection
                3. Purchase agreement review
                4. Financing arrangement
                5. Closing and deed transfer
                
                **Important Considerations:**
                - Verify clear title
                - Review all disclosures
                - Understand financing terms
                - Get property surveyed
                - Review HOA rules (if applicable)
                
                **Recommended:** Hire real estate attorney to review contracts
                """)
                
            elif issue_type == "Lease/rental":
                if ownership_status == "Tenant":
                    st.write("""
                    **Tenant Rights:**
                    - Habitable living conditions
                    - Privacy rights
                    - Protection from illegal eviction
                    - Return of security deposit
                    - Fair housing protections
                    
                    **Common Issues:**
                    - Repairs and maintenance
                    - Security deposit disputes
                    - Eviction notices
                    - Rent increases
                    - Lease violations
                    
                    **Actions:**
                    1. Document all issues (photos, written requests)
                    2. Communicate in writing
                    3. Know your state/local tenant laws
                    4. Keep rent payment records
                    5. Review lease carefully
                    """)
                else:  # Landlord
                    st.write("""
                    **Landlord Obligations:**
                    - Maintain habitable premises
                    - Follow eviction procedures
                    - Return security deposit timely
                    - Respect tenant privacy
                    - Follow fair housing laws
                    
                    **Common Issues:**
                    - Non-payment of rent
                    - Property damage
                    - Lease violations
                    - Eviction procedures
                    
                    **Important:**
                    - Follow legal eviction process
                    - Document everything
                    - Understand fair housing laws
                    - Keep detailed records
                    """)
                    
            elif issue_type == "Eminent domain":
                st.error("**Government Taking**")
                st.write("""
                **Eminent Domain Rights:**
                - Property can only be taken for public use
                - You must receive just compensation
                - Right to challenge the taking
                - Right to challenge compensation amount
                
                **Actions:**
                1. Do NOT sign anything immediately
                2. Get independent property appraisal
                3. Hire eminent domain attorney
                4. Understand your rights to challenge
                5. Negotiate compensation
                
                **Relevant Case:** Kelo v. City of New London, 545 U.S. 469 (2005)
                
                **Note:** Time limits apply - act quickly
                """)
    
    def family_law_expert(self):
        """Family law expert system using if-else rules."""
        st.markdown("### Step 2: Family Law Questions")
        
        col1, col2 = st.columns(2)
        
        with col1:
            issue_type = st.selectbox("Issue type:", 
                                     ["Divorce", "Child custody", "Child support", 
                                      "Spousal support", "Adoption", "Domestic violence"],
                                     key="family_issue")
            marital_status = st.radio("Current marital status:", 
                                     ["Married", "Separated", "Divorced", "Never married"],
                                     key="marital")
        
        with col2:
            has_children = st.radio("Children involved?", 
                                   ["Yes", "No"], key="children")
            if has_children == "Yes":
                num_children = st.number_input("Number of children:", 
                                              min_value=1, max_value=10, value=1,
                                              key="num_children")
            
            state = st.text_input("State:", placeholder="e.g., California", key="state")
        
        if st.button("Analyze Family Law Issue", type="primary", use_container_width=True):
            st.markdown("---")
            st.markdown("### Analysis Results")
            
            if issue_type == "Divorce":
                st.write("**Divorce Process Overview**")
                st.write("""
                **Grounds for Divorce:**
                - No-fault divorce (most states)
                - Irreconcilable differences
                - Legal separation period (varies by state)
                
                **Key Issues to Address:**
                1. Division of marital property
                2. Division of debts
                3. Spousal support/alimony
                """)
                
                if has_children == "Yes":
                    st.write("""
                    4. Child custody (legal and physical)
                    5. Child support
                    6. Visitation schedule
                    """)
                
                st.write("""
                **Types of Divorce:**
                - Uncontested (agreement on all issues)
                - Contested (disputes requiring court)
                - Mediation
                - Collaborative divorce
                
                **Immediate Actions:**
                1. Gather financial documents
                2. Open individual bank account
                3. Document assets and debts
                4. Consider temporary support
                5. Consult family law attorney
                6. Do not hide assets
                
                **Timeline:** Varies by state (often 6 months to 1 year minimum)
                """)
                
            elif issue_type == "Child custody":
                st.info("Best Interest of Child Standard")
                st.write("""
                **Courts Consider:**
                - Child's age and preferences
                - Parent's ability to provide care
                - Child's relationships with each parent
                - Stability of home environment
                - Parent's physical and mental health
                - History of domestic violence
                - Child's adjustment to school/community
                
                **Types of Custody:**
                1. **Legal Custody:** Decision-making authority
                   - Sole legal custody
                   - Joint legal custody
                
                2. **Physical Custody:** Where child lives
                   - Primary physical custody
                   - Joint physical custody
                
                **Visitation:**
                - Reasonable visitation
                - Fixed schedule
                - Supervised visitation (if necessary)
                
                **Actions:**
                1. Document your involvement
                2. Maintain stable environment
                3. Keep communication records
                4. Attend all hearings
                5. Consider mediation
                6. Focus on child's best interest
                
                **Relevant Law:** Uniform Marriage and Divorce Act
                """)
                
            elif issue_type == "Child support":
                st.write("**Child Support Guidelines**")
                st.write("""
                **Calculation Factors:**
                - Both parents' incomes
                - Number of children
                - Custody arrangement
                - Healthcare costs
                - Childcare costs
                - Other children parent supports
                
                **Important Points:**
                - States use specific formulas
                - Non-custodial parent typically pays
                - Can be modified if circumstances change
                - Failure to pay has serious consequences
                
                **Enforcement:**
                - Wage garnishment
                - Tax refund intercept
                - License suspension
                - Contempt of court
                
                **Modification:**
                - Significant change in income
                - Change in custody
                - Change in child's needs
                - Must petition court
                """)
                
            elif issue_type == "Domestic violence":
                st.error("Immediate Danger - Emergency Resources")
                st.write("""
                **If in immediate danger:**
                - Call 911
                - National Domestic Violence Hotline: 1-800-799-7233
                - Leave safely when possible
                
                **Legal Protections:**
                1. **Restraining Order / Protective Order:**
                   - Emergency protective order (immediate)
                   - Temporary restraining order
                   - Permanent restraining order
                
                2. **Criminal Charges:**
                   - Assault
                   - Battery
                   - Criminal threats
                   - Stalking
                
                **Actions:**
                1. Get to safe location
                2. Document all abuse (photos, medical records)
                3. File police report
                4. Obtain restraining order
                5. Contact domestic violence shelter
                6. Preserve evidence (texts, voicemails)
                7. Tell trusted friends/family
                
                **Resources:**
                - Domestic violence shelters
                - Legal aid services
                - Counseling services
                - Victim advocates
                
                **In Custody Cases:**
                - Domestic violence heavily considered
                - May result in supervised visitation
                - Can affect custody determination
                """)
    
    def render_document_analysis_page(self):
        """Render the document analysis page."""
        st.markdown('<h2 class="section-header"> Document Analysis</h2>', 
                   unsafe_allow_html=True)
        
        col1, col2 = st.columns([1, 1])
        
        with col1:
            self.render_document_upload()
        
        with col2:
            self.render_document_results()
    
    def render_document_upload(self):
        """Render document upload interface."""
        st.markdown("### Upload Legal Document")
        
        uploaded_file = st.file_uploader(
            "Choose a legal document:",
            type=['pdf', 'docx', 'txt'],
            help="Supported formats: PDF, DOCX, TXT"
        )
        
        if uploaded_file is not None:
            try:
                with st.spinner("Analyzing document..."):
                    # Process document
                    file_bytes = uploaded_file.read()
                    analysis = self.document_processor.process_document_from_bytes(
                        file_bytes, uploaded_file.name
                    )
                    
                    # Store results
                    st.session_state.current_analysis = analysis
                    st.session_state.analysis_results.append({
                        'timestamp': datetime.now(),
                        'filename': uploaded_file.name,
                        'analysis': analysis
                    })
                    
                    st.success(f"Successfully analyzed: {uploaded_file.name}")
                    
            except Exception as e:
                st.error(f"Error analyzing document: {e}")
    
    def render_document_results(self):
        """Render document analysis results."""
        st.markdown("### Analysis Results")
        
        if hasattr(st.session_state, 'current_analysis'):
            analysis = st.session_state.current_analysis
            doc_info = analysis.document_info
            
            # Document overview
            st.markdown(f"**Document:** {doc_info.file_name}")
            st.markdown(f"**Type:** {doc_info.document_type}")
            
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Word Count", doc_info.word_count)
            with col2:
                st.metric("Confidence", f"{analysis.confidence:.1%}")
            
            # Tabs for detailed results
            tab1, tab2, tab3, tab4 = st.tabs(["Summary", "Entities", "Issues", "Recommendations"])
            
            with tab1:
                st.write("**Summary:**")
                st.write(doc_info.summary)
                
                if doc_info.parties:
                    st.write("**Parties:**")
                    for party in doc_info.parties:
                        st.write(f"• {party}")
            
            with tab2:
                if doc_info.key_entities:
                    for entity in doc_info.key_entities:
                        st.write(f"• {entity}")
                else:
                    st.info("No entities extracted.")
            
            with tab3:
                if analysis.legal_issues:
                    for issue in analysis.legal_issues:
                        st.write(f"• {issue}")
                else:
                    st.info("No specific legal issues identified.")
            
            with tab4:
                for rec in analysis.recommendations:
                    st.write(f"• {rec}")
        else:
            st.info("Upload a document to see analysis results.")
    
    def render_knowledge_base_page(self):
        """Render the knowledge base management page."""
        st.markdown('<h2 class="section-header"> Knowledge Base Management</h2>', 
                   unsafe_allow_html=True)
        
        tab1, tab2, tab3 = st.tabs(["Rules", "Cases", "Statistics"])
        
        with tab1:
            self.render_rules_management()
        
        with tab2:
            self.render_cases_management()
        
        with tab3:
            self.render_kb_statistics()
    
    def render_rules_management(self):
        """Render rules management interface."""
        st.markdown("### Legal Rules")
        
        # Add new rule form
        with st.expander("Add New Rule"):
            with st.form("add_rule_form"):
                rule_name = st.text_input("Rule Name:")
                rule_domain = st.selectbox("Domain:", 
                    ["contract", "tort", "criminal", "family", "employment", "property"])
                conditions = st.text_area("Conditions (one per line):")
                conclusion = st.text_input("Conclusion:")
                confidence = st.slider("Confidence:", 0.0, 1.0, 0.8)
                source = st.text_input("Source/Citation:")
                
                if st.form_submit_button("Add Rule"):
                    if rule_name and conclusion:
                        rule = LegalRule(
                            rule_id=str(uuid.uuid4()),
                            name=rule_name,
                            domain=rule_domain,
                            conditions=conditions.split('\n'),
                            conclusion=conclusion,
                            confidence=confidence,
                            source=source
                        )
                        
                        if self.kb.add_rule(rule):
                            st.success("Rule added successfully!")
                        else:
                            st.error("Failed to add rule.")
        
        # Display existing rules
        st.markdown("### Existing Rules")
        stats = self.kb.get_statistics()
        if stats.get('total_rules', 0) > 0:
            domain_filter = st.selectbox("Filter by domain:", 
                ["all"] + list(stats.get('rules_by_domain', {}).keys()))
            
            # This would display rules from the database
            st.info("Rules display functionality would be implemented here.")
        else:
            st.info("No rules in the knowledge base yet.")
    
    def render_cases_management(self):
        """Render cases management interface."""
        st.markdown("### Legal Cases")
        
        # Add new case form
        with st.expander("Add New Case"):
            with st.form("add_case_form"):
                case_title = st.text_input("Case Title:")
                court = st.text_input("Court:")
                year = st.number_input("Year:", min_value=1900, max_value=2024, value=2023)
                domain = st.selectbox("Domain:", 
                    ["contract", "tort", "criminal", "family", "employment", "property"])
                holding = st.text_area("Holding:")
                reasoning = st.text_area("Reasoning:")
                citation = st.text_input("Citation:")
                keywords = st.text_input("Keywords (comma-separated):")
                
                if st.form_submit_button("Add Case"):
                    if case_title and holding:
                        case = LegalCase(
                            case_id=str(uuid.uuid4()),
                            title=case_title,
                            court=court,
                            year=year,
                            domain=domain,
                            facts=[],  # Could be extracted from reasoning
                            legal_issues=[],  # Could be extracted
                            holding=holding,
                            reasoning=reasoning,
                            citation=citation,
                            keywords=keywords.split(',')
                        )
                        
                        if self.kb.add_case(case):
                            st.success("Case added successfully!")
                        else:
                            st.error("Failed to add case.")
        
        # Display existing cases
        st.markdown("### Case Database")
        stats = self.kb.get_statistics()
        if stats.get('total_cases', 0) > 0:
            st.info("Cases display functionality would be implemented here.")
        else:
            st.info("No cases in the knowledge base yet.")
    
    def render_kb_statistics(self):
        """Render knowledge base statistics."""
        stats = self.kb.get_statistics()
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Total Rules", stats.get('total_rules', 0))
        with col2:
            st.metric("Total Cases", stats.get('total_cases', 0))
        with col3:
            st.metric("Total Facts", stats.get('total_facts', 0))
        
        # Domain distribution charts
        if stats.get('rules_by_domain'):
            st.markdown("### Rules by Domain")
            domain_data = pd.DataFrame(
                list(stats['rules_by_domain'].items()),
                columns=['Domain', 'Count']
            )
            fig = px.pie(domain_data, values='Count', names='Domain', 
                        title="Distribution of Rules by Legal Domain")
            st.plotly_chart(fig, use_container_width=True)
    
    def render_case_research_page(self):
        """Render the case research page."""
        st.markdown('<h2 class="section-header">Case Research</h2>', 
                   unsafe_allow_html=True)
        
        # Search interface
        st.markdown("### Search Legal Cases & Research")
        
        col1, col2, col3 = st.columns([3, 1, 1])
        
        with col1:
            search_query = st.text_input("Search cases:", 
                placeholder="Enter keywords, case names, or legal concepts...",
                key="case_search_query")
        
        with col2:
            search_domain = st.selectbox("Domain:", 
                ["all", "contract", "tort", "criminal", "family", "employment", "property"],
                key="case_search_domain")
        
        with col3:
            sort_by = st.selectbox("Sort by:",
                ["relevance", "year_desc", "year_asc", "title"],
                key="case_sort")
        
        # Advanced search options
        with st.expander("Advanced Search Options"):
            adv_col1, adv_col2, adv_col3 = st.columns(3)
            
            with adv_col1:
                year_from = st.number_input("Year from:", 
                    min_value=1000, max_value=3025, value=1700, key="year_from")
            
            with adv_col2:
                year_to = st.number_input("Year to:", 
                    min_value=1000, max_value=3025, value=2025, key="year_to")
            
            with adv_col3:
                court_filter = st.text_input("Court:", 
                    placeholder="e.g., Supreme Court", key="court_filter")
        
        if st.button("Search Cases", type="primary", use_container_width=True):
            if search_query:
                self.perform_case_search(search_query, search_domain, sort_by, 
                                        year_from, year_to, court_filter)
            else:
                st.warning("Please enter a search query.")
        
        st.markdown("---")
        
        # Display search results if available
        if 'search_results' in st.session_state and st.session_state.search_results:
            self.display_search_results(st.session_state.search_results)
        else:
            # Show featured/recent cases when no search is performed
            self.display_featured_cases()
    
    def perform_case_search(self, query: str, domain: str, sort_by: str,
                           year_from: int, year_to: int, court_filter: str):
        """Perform case search with filters."""
        with st.spinner("Searching legal database..."):
            try:
                # Search in knowledge base
                results = self.kb.search_cases(query, domain if domain != "all" else None)
                
                # Apply filters
                if results:
                    # Year filter
                    results = [c for c in results if year_from <= c.year <= year_to]
                    
                    # Court filter
                    if court_filter:
                        results = [c for c in results 
                                 if court_filter.lower() in c.court.lower()]
                    
                    # Sorting
                    if sort_by == "year_desc":
                        results.sort(key=lambda x: x.year, reverse=True)
                    elif sort_by == "year_asc":
                        results.sort(key=lambda x: x.year)
                    elif sort_by == "title":
                        results.sort(key=lambda x: x.title)
                
                st.session_state.search_results = results
                st.session_state.search_query = query
                
                if results:
                    st.success(f"Found {len(results)} case(s) matching your search.")
                else:
                    st.warning("No cases found matching your criteria. Try different keywords or filters.")
                    
            except Exception as e:
                st.error(f"Error performing search: {e}")
                st.session_state.search_results = []
    
    def display_search_results(self, results: List[LegalCase]):
        """Display search results."""
        st.markdown(f"### Search Results ({len(results)} cases)")
        
        if not results:
            st.info("No cases found. Try adjusting your search criteria.")
            return
        
        # Display results in cards
        for i, case in enumerate(results):
            with st.expander(f"{case.title} ({case.year})"):
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    st.markdown(f"**Court:** {case.court}")
                    st.markdown(f"**Domain:** {case.domain.title()}")
                    st.markdown(f"**Citation:** {case.citation}")
                
                with col2:
                    st.markdown(f"**Year:** {case.year}")
                    if case.keywords:
                        st.markdown(f"**Keywords:** {', '.join(case.keywords[:5])}")
                
                st.markdown("---")
                
                # Facts
                if case.facts:
                    st.markdown("**Facts:**")
                    for fact in case.facts:
                        st.write(f"• {fact}")
                
                # Legal Issues
                if case.legal_issues:
                    st.markdown("**Legal Issues:**")
                    for issue in case.legal_issues:
                        st.write(f"• {issue}")
                
                # Holding
                st.markdown("**Holding:**")
                st.info(case.holding)
                
                # Reasoning
                if case.reasoning:
                    with st.expander("Court's Reasoning"):
                        st.write(case.reasoning)
                
                # Actions
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("Cite Case", key=f"cite_{i}"):
                        st.code(case.citation, language=None)
                # with col2:
                #     if st.button("Use in Query", key=f"use_{i}"):
                #         st.session_state.selected_case = case
                #         st.info("Case saved for reference in consultation.")
                with col2:
                    if st.button("Export", key=f"export_{i}"):
                        case_text = self.export_case_to_text(case)
                        st.download_button(
                            "Download Case Summary",
                            case_text,
                            file_name=f"{case.title.replace(' ', '_')}.txt",
                            key=f"download_{i}"
                        )
    
    def display_featured_cases(self):
        """Display featured or recent cases."""
        st.markdown("### Featured Cases")
        
        try:
            # Get all cases from knowledge base
            stats = self.kb.get_statistics()
            
            if stats.get('total_cases', 0) == 0:
                st.info("""
                No cases in the knowledge base yet. 
                
                **Get started:**
                1. Navigate to the **Knowledge Base** page
                2. Add sample legal cases to the database
                3. Return here to search and explore cases
                
                Or use the search bar above to look for specific legal concepts.
                """)
                
                # Show example searches
                st.markdown("### Example Searches")
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.markdown("**Contract Law**")
                    st.write("• breach of contract")
                    st.write("• consideration")
                    st.write("• specific performance")
                
                with col2:
                    st.markdown("**Tort Law**")
                    st.write("• negligence")
                    st.write("• duty of care")
                    st.write("• damages")
                
                with col3:
                    st.markdown("**Criminal Law**")
                    st.write("• intent")
                    st.write("• reasonable doubt")
                    st.write("• self-defense")
            else:
                # Display some sample cases
                st.info(f"The knowledge base contains {stats['total_cases']} case(s). Use the search above to explore them.")
                
                # Quick search buttons
                # st.markdown("### 🚀 Quick Search")
                # col1, col2, col3 = st.columns(3)
                
                # with col1:
                #     if st.button("Contract Cases", use_container_width=True):
                #         st.session_state.case_search_query = "contract"
                #         st.session_state.case_search_domain = "contract"
                #         st.rerun()
                
                # with col2:
                #     if st.button("Criminal Cases", use_container_width=True):
                #         st.session_state.case_search_query = "criminal"
                #         st.session_state.case_search_domain = "criminal"
                #         st.rerun()
                
                # with col3:
                #     if st.button("Recent Cases", use_container_width=True):
                #         st.session_state.case_search_query = "2020"
                #         st.session_state.case_sort = "year_desc"
                #         st.rerun()
                        
        except Exception as e:
            st.error(f"Error loading featured cases: {e}")
    
    def export_case_to_text(self, case: LegalCase) -> str:
        """Export case details to text format."""
        text = f"""
{case.title}
{'=' * len(case.title)}

Court: {case.court}
Year: {case.year}
Domain: {case.domain}
Citation: {case.citation}

FACTS:
{chr(10).join(['• ' + fact for fact in case.facts]) if case.facts else 'N/A'}

LEGAL ISSUES:
{chr(10).join(['• ' + issue for issue in case.legal_issues]) if case.legal_issues else 'N/A'}

HOLDING:
{case.holding}

REASONING:
{case.reasoning}

KEYWORDS:
{', '.join(case.keywords) if case.keywords else 'N/A'}

---
Generated by Legal Advisory Expert System
Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
        return text
    
    def render_analytics_page(self):
        """Render the system analytics page."""
        st.markdown('<h2 class="section-header"> System Analytics</h2>', 
                   unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### Usage Statistics")
            
            # Mock data for demonstration
            if st.session_state.chat_history:
                st.metric("Total Consultations", len(st.session_state.chat_history))
                
                # Domain distribution
                domains = [chat['query'].domain for chat in st.session_state.chat_history]
                domain_counts = pd.Series(domains).value_counts()
                
                fig = px.bar(x=domain_counts.values, y=domain_counts.index, 
                           orientation='h', title="Consultations by Domain")
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No consultation data available yet.")
        
        with col2:
            st.markdown("### System Performance")
            
            # Performance metrics
            if st.session_state.chat_history:
                confidences = [chat['advice'].confidence for chat in st.session_state.chat_history]
                avg_confidence = sum(confidences) / len(confidences)
                
                st.metric("Average Confidence", f"{avg_confidence:.1%}")
                
                # Confidence distribution
                fig = px.histogram(x=confidences, nbins=10, 
                                 title="Distribution of Advice Confidence")
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No performance data available yet.")


def main():
    """Main application entry point."""
    app = LegalAdvisoryApp()
    app.run()


if __name__ == "__main__":
    main()