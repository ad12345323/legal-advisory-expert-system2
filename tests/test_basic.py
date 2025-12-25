"""
Test Suite for Legal Advisory Expert System
==========================================

Basic test cases to validate system functionality.
"""

import unittest
import sys
from pathlib import Path

# Add src directory to path
sys.path.append(str(Path(__file__).parent.parent / "src"))

from knowledge_base import KnowledgeBase, LegalRule, LegalFact, LegalCase
from inference_engine import InferenceEngine, UserQuery, QueryProcessor


class TestKnowledgeBase(unittest.TestCase):
    """Test the knowledge base functionality."""
    
    def setUp(self):
        """Set up test database."""
        self.kb = KnowledgeBase(":memory:")  # Use in-memory database for testing
    
    def test_add_rule(self):
        """Test adding a legal rule."""
        rule = LegalRule(
            rule_id="test_001",
            name="Test Rule",
            domain="contract",
            conditions=["condition 1", "condition 2"],
            conclusion="test conclusion",
            confidence=0.8,
            source="test source"
        )
        
        result = self.kb.add_rule(rule)
        self.assertTrue(result)
    
    def test_add_case(self):
        """Test adding a legal case."""
        case = LegalCase(
            case_id="test_case_001",
            title="Test Case",
            court="Test Court",
            year=2023,
            domain="contract",
            facts=["fact 1", "fact 2"],
            legal_issues=["issue 1"],
            holding="test holding",
            reasoning="test reasoning",
            citation="Test Citation",
            keywords=["test", "contract"]
        )
        
        result = self.kb.add_case(case)
        self.assertTrue(result)
    
    def test_search_knowledge(self):
        """Test searching the knowledge base."""
        # Add test data
        rule = LegalRule(
            rule_id="search_test",
            name="Search Test Rule",
            domain="contract",
            conditions=["contract exists"],
            conclusion="contract is valid",
            confidence=0.9,
            source="test"
        )
        self.kb.add_rule(rule)
        
        # Search
        results = self.kb.search_knowledge("contract", ["contract"])
        self.assertIn('rules', results)
        self.assertGreater(len(results['rules']), 0)


class TestInferenceEngine(unittest.TestCase):
    """Test the inference engine."""
    
    def setUp(self):
        """Set up test inference engine."""
        self.kb = KnowledgeBase(":memory:")
        self.engine = InferenceEngine(self.kb)
        
        # Add test rule
        rule = LegalRule(
            rule_id="test_rule",
            name="Contract Formation",
            domain="contract",
            conditions=["offer exists", "acceptance exists"],
            conclusion="valid contract formed",
            confidence=0.9,
            source="test"
        )
        self.kb.add_rule(rule)
    
    def test_process_query(self):
        """Test processing a user query."""
        query = UserQuery(
            query_id="test_query",
            question="Is my contract valid?",
            facts=["I made an offer", "They accepted"],
            domain="contract",
            keywords=["contract", "valid"]
        )
        
        advice = self.engine.process_query(query)
        
        self.assertEqual(advice.query_id, "test_query")
        self.assertIsInstance(advice.confidence, float)
        self.assertGreater(len(advice.advice), 0)


class TestQueryProcessor(unittest.TestCase):
    """Test the query processor."""
    
    def test_extract_keywords(self):
        """Test keyword extraction."""
        text = "I have a contract dispute with breach of terms"
        keywords = QueryProcessor.extract_keywords(text)
        
        self.assertIn("contract", keywords)
        self.assertIn("breach", keywords)
    
    def test_determine_domain(self):
        """Test domain determination."""
        text = "breach of contract with damages"
        keywords = ["contract", "breach", "damages"]
        domain = QueryProcessor.determine_domain(text, keywords)
        
        self.assertEqual(domain, "contract")
    
    def test_extract_facts(self):
        """Test fact extraction."""
        text = "I have a contract. The defendant breached it. There was damage."
        facts = QueryProcessor.extract_facts_from_text(text)
        
        self.assertGreater(len(facts), 0)


class TestDocumentProcessor(unittest.TestCase):
    """Test document processing (basic tests only due to dependencies)."""
    
    def test_classification_patterns(self):
        """Test document type classification patterns."""
        # Import here to handle missing dependencies gracefully
        try:
            from document_processor import DocumentProcessor
            processor = DocumentProcessor()
            
            contract_text = "This agreement is made between party of the first part"
            doc_type = processor._classify_document_type(contract_text)
            self.assertEqual(doc_type, "contract")
            
        except ImportError:
            self.skipTest("Document processor dependencies not available")


if __name__ == '__main__':
    unittest.main()