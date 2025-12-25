"""
Sample Data Loader for Legal Advisory Expert System
===================================================

This script loads sample legal knowledge into the system database.
"""

import sys
from pathlib import Path

# Add src directory to path
sys.path.append(str(Path(__file__).parent.parent / "src"))

from knowledge_base import KnowledgeBase, LegalRule, LegalFact, LegalCase
import json


def load_sample_data():
    """Load sample legal knowledge into the database."""
    # Initialize knowledge base
    kb = KnowledgeBase("data/legal_kb.db")
    
    # Load sample data from JSON
    sample_data_path = Path(__file__).parent / "sample_knowledge.json"
    
    try:
        with open(sample_data_path, 'r') as f:
            data = json.load(f)
        
        # Load rules
        print("Loading legal rules...")
        for rule_data in data.get('rules', []):
            rule = LegalRule(**rule_data)
            if kb.add_rule(rule):
                print(f"  ✓ Added rule: {rule.name}")
            else:
                print(f"  ✗ Failed to add rule: {rule.name}")
        
        # Load facts  
        print("\nLoading legal facts...")
        for fact_data in data.get('facts', []):
            fact = LegalFact(**fact_data)
            if kb.add_fact(fact):
                print(f"  ✓ Added fact: {fact.statement[:50]}...")
            else:
                print(f"  ✗ Failed to add fact: {fact.statement[:50]}...")
        
        # Load cases
        print("\nLoading legal cases...")
        for case_data in data.get('cases', []):
            case = LegalCase(**case_data)
            if kb.add_case(case):
                print(f"  ✓ Added case: {case.title}")
            else:
                print(f"  ✗ Failed to add case: {case.title}")
        
        # Print statistics
        stats = kb.get_statistics()
        print(f"\n📊 Knowledge Base Statistics:")
        print(f"Total Rules: {stats.get('total_rules', 0)}")
        print(f"Total Facts: {stats.get('total_facts', 0)}")
        print(f"Total Cases: {stats.get('total_cases', 0)}")
        
        if stats.get('rules_by_domain'):
            print("\nRules by Domain:")
            for domain, count in stats['rules_by_domain'].items():
                print(f"  {domain}: {count}")
        
        if stats.get('cases_by_domain'):
            print("\nCases by Domain:")
            for domain, count in stats['cases_by_domain'].items():
                print(f"  {domain}: {count}")
        
        print("\n✅ Sample data loaded successfully!")
        
    except Exception as e:
        print(f"❌ Error loading sample data: {e}")


if __name__ == "__main__":
    load_sample_data()