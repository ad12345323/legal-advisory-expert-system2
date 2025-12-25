"""
Knowledge Base System for Legal Advisory Expert System
======================================================

This module manages the legal knowledge base including:
- Legal facts and rules
- Case precedents and citations
- Statutory provisions
- Legal concepts and relationships
"""

import json
import sqlite3
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from pathlib import Path


@dataclass
class LegalRule:
    """Represents a legal rule with conditions and conclusions."""
    rule_id: str
    name: str
    domain: str  # e.g., 'criminal', 'civil', 'contract', 'tort'
    conditions: List[str]  # List of condition statements
    conclusion: str
    confidence: float  # 0.0 to 1.0
    source: str  # Citation or source reference
    priority: int = 1


@dataclass
class LegalFact:
    """Represents a legal fact or case detail."""
    fact_id: str
    statement: str
    category: str  # e.g., 'evidence', 'circumstance', 'precedent'
    domain: str
    confidence: float
    source: Optional[str] = None


@dataclass
class LegalCase:
    """Represents a legal case with details and outcome."""
    case_id: str
    title: str
    court: str
    year: int
    domain: str
    facts: List[str]
    legal_issues: List[str]
    holding: str
    reasoning: str
    citation: str
    keywords: List[str]


class KnowledgeBase:
    """Main knowledge base manager for legal information."""
    
    def __init__(self, db_path: str = "data/legal_kb.db"):
        self.db_path = db_path
        self.rules: Dict[str, LegalRule] = {}
        self.facts: Dict[str, LegalFact] = {}
        self.cases: Dict[str, LegalCase] = {}
        self._init_database()
    
    def _init_database(self):
        """Initialize the SQLite database for knowledge storage."""
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create tables
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS rules (
                rule_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                domain TEXT NOT NULL,
                conditions TEXT NOT NULL,
                conclusion TEXT NOT NULL,
                confidence REAL NOT NULL,
                source TEXT,
                priority INTEGER DEFAULT 1
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS facts (
                fact_id TEXT PRIMARY KEY,
                statement TEXT NOT NULL,
                category TEXT NOT NULL,
                domain TEXT NOT NULL,
                confidence REAL NOT NULL,
                source TEXT
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS cases (
                case_id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                court TEXT NOT NULL,
                year INTEGER NOT NULL,
                domain TEXT NOT NULL,
                facts TEXT NOT NULL,
                legal_issues TEXT NOT NULL,
                holding TEXT NOT NULL,
                reasoning TEXT NOT NULL,
                citation TEXT NOT NULL,
                keywords TEXT NOT NULL
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_rule(self, rule: LegalRule) -> bool:
        """Add a legal rule to the knowledge base."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT OR REPLACE INTO rules 
                (rule_id, name, domain, conditions, conclusion, confidence, source, priority)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                rule.rule_id, rule.name, rule.domain,
                json.dumps(rule.conditions), rule.conclusion,
                rule.confidence, rule.source, rule.priority
            ))
            
            conn.commit()
            conn.close()
            
            self.rules[rule.rule_id] = rule
            return True
        except Exception as e:
            print(f"Error adding rule: {e}")
            return False
    
    def add_fact(self, fact: LegalFact) -> bool:
        """Add a legal fact to the knowledge base."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT OR REPLACE INTO facts 
                (fact_id, statement, category, domain, confidence, source)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                fact.fact_id, fact.statement, fact.category,
                fact.domain, fact.confidence, fact.source
            ))
            
            conn.commit()
            conn.close()
            
            self.facts[fact.fact_id] = fact
            return True
        except Exception as e:
            print(f"Error adding fact: {e}")
            return False
    
    def add_case(self, case: LegalCase) -> bool:
        """Add a legal case to the knowledge base."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT OR REPLACE INTO cases 
                (case_id, title, court, year, domain, facts, legal_issues, 
                 holding, reasoning, citation, keywords)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                case.case_id, case.title, case.court, case.year, case.domain,
                json.dumps(case.facts), json.dumps(case.legal_issues),
                case.holding, case.reasoning, case.citation, 
                json.dumps(case.keywords)
            ))
            
            conn.commit()
            conn.close()
            
            self.cases[case.case_id] = case
            return True
        except Exception as e:
            print(f"Error adding case: {e}")
            return False
    
    def get_rules_by_domain(self, domain: str) -> List[LegalRule]:
        """Retrieve all rules for a specific legal domain."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT rule_id, name, domain, conditions, conclusion, confidence, source, priority
            FROM rules WHERE domain = ? ORDER BY priority DESC, confidence DESC
        ''', (domain,))
        
        rules = []
        for row in cursor.fetchall():
            rule = LegalRule(
                rule_id=row[0],
                name=row[1],
                domain=row[2],
                conditions=json.loads(row[3]),
                conclusion=row[4],
                confidence=row[5],
                source=row[6],
                priority=row[7]
            )
            rules.append(rule)
        
        conn.close()
        return rules
    
    def get_cases_by_keywords(self, keywords: List[str]) -> List[LegalCase]:
        """Find cases by matching keywords."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Build query with keyword matching
        keyword_conditions = []
        params = []
        for keyword in keywords:
            keyword_conditions.append("keywords LIKE ?")
            params.append(f"%{keyword.lower()}%")
        
        if keyword_conditions:
            query = f'''
                SELECT case_id, title, court, year, domain, facts, legal_issues,
                       holding, reasoning, citation, keywords
                FROM cases WHERE {" OR ".join(keyword_conditions)}
            '''
            cursor.execute(query, params)
        else:
            cursor.execute("SELECT * FROM cases")
        
        cases = []
        for row in cursor.fetchall():
            case = LegalCase(
                case_id=row[0],
                title=row[1],
                court=row[2],
                year=row[3],
                domain=row[4],
                facts=json.loads(row[5]),
                legal_issues=json.loads(row[6]),
                holding=row[7],
                reasoning=row[8],
                citation=row[9],
                keywords=json.loads(row[10])
            )
            cases.append(case)
        
        conn.close()
        return cases
    
    def search_cases(self, query: str, domain: Optional[str] = None) -> List[LegalCase]:
        """Search for cases by query string and optional domain filter."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        query_lower = query.lower()
        
        # Build SQL query
        if domain:
            sql = '''
                SELECT case_id, title, court, year, domain, facts, legal_issues,
                       holding, reasoning, citation, keywords
                FROM cases 
                WHERE domain = ? AND (
                    LOWER(title) LIKE ? OR 
                    LOWER(holding) LIKE ? OR 
                    LOWER(reasoning) LIKE ? OR
                    LOWER(keywords) LIKE ? OR
                    LOWER(citation) LIKE ?
                )
            '''
            params = (domain, f"%{query_lower}%", f"%{query_lower}%", 
                     f"%{query_lower}%", f"%{query_lower}%", f"%{query_lower}%")
        else:
            sql = '''
                SELECT case_id, title, court, year, domain, facts, legal_issues,
                       holding, reasoning, citation, keywords
                FROM cases 
                WHERE LOWER(title) LIKE ? OR 
                      LOWER(holding) LIKE ? OR 
                      LOWER(reasoning) LIKE ? OR
                      LOWER(keywords) LIKE ? OR
                      LOWER(citation) LIKE ?
            '''
            params = (f"%{query_lower}%", f"%{query_lower}%", f"%{query_lower}%",
                     f"%{query_lower}%", f"%{query_lower}%")
        
        cursor.execute(sql, params)
        
        cases = []
        for row in cursor.fetchall():
            case = LegalCase(
                case_id=row[0],
                title=row[1],
                court=row[2],
                year=row[3],
                domain=row[4],
                facts=json.loads(row[5]),
                legal_issues=json.loads(row[6]),
                holding=row[7],
                reasoning=row[8],
                citation=row[9],
                keywords=json.loads(row[10])
            )
            cases.append(case)
        
        conn.close()
        return cases
    
    def search_knowledge(self, query: str, domains: List[str] = None) -> Dict[str, List]:
        """Search across all knowledge types for relevant information."""
        results = {
            'rules': [],
            'facts': [],
            'cases': []
        }
        
        query_lower = query.lower()
        
        # Search rules
        for rule in self.rules.values():
            if domains and rule.domain not in domains:
                continue
            if (query_lower in rule.name.lower() or 
                query_lower in rule.conclusion.lower() or
                any(query_lower in condition.lower() for condition in rule.conditions)):
                results['rules'].append(rule)
        
        # Search facts
        for fact in self.facts.values():
            if domains and fact.domain not in domains:
                continue
            if query_lower in fact.statement.lower():
                results['facts'].append(fact)
        
        # Search cases
        for case in self.cases.values():
            if domains and case.domain not in domains:
                continue
            if (query_lower in case.title.lower() or
                query_lower in case.holding.lower() or
                any(query_lower in keyword.lower() for keyword in case.keywords)):
                results['cases'].append(case)
        
        return results
    
    def load_from_json(self, file_path: str):
        """Load knowledge base from JSON file."""
        try:
            with open(file_path, 'r') as f:
                data = json.load(f)
            
            # Load rules
            for rule_data in data.get('rules', []):
                rule = LegalRule(**rule_data)
                self.add_rule(rule)
            
            # Load facts
            for fact_data in data.get('facts', []):
                fact = LegalFact(**fact_data)
                self.add_fact(fact)
            
            # Load cases
            for case_data in data.get('cases', []):
                case = LegalCase(**case_data)
                self.add_case(case)
            
            print(f"Successfully loaded knowledge base from {file_path}")
            
        except Exception as e:
            print(f"Error loading knowledge base: {e}")
    
    def export_to_json(self, file_path: str):
        """Export knowledge base to JSON file."""
        try:
            data = {
                'rules': [rule.__dict__ for rule in self.rules.values()],
                'facts': [fact.__dict__ for fact in self.facts.values()],
                'cases': [case.__dict__ for case in self.cases.values()]
            }
            
            with open(file_path, 'w') as f:
                json.dump(data, f, indent=2, default=str)
            
            print(f"Knowledge base exported to {file_path}")
            
        except Exception as e:
            print(f"Error exporting knowledge base: {e}")
    
    def get_statistics(self) -> Dict[str, int]:
        """Get statistics about the knowledge base."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        stats = {}
        
        # Count rules by domain
        cursor.execute("SELECT domain, COUNT(*) FROM rules GROUP BY domain")
        stats['rules_by_domain'] = dict(cursor.fetchall())
        
        # Count facts by domain
        cursor.execute("SELECT domain, COUNT(*) FROM facts GROUP BY domain")
        stats['facts_by_domain'] = dict(cursor.fetchall())
        
        # Count cases by domain
        cursor.execute("SELECT domain, COUNT(*) FROM cases GROUP BY domain")
        stats['cases_by_domain'] = dict(cursor.fetchall())
        
        # Total counts
        cursor.execute("SELECT COUNT(*) FROM rules")
        stats['total_rules'] = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM facts")
        stats['total_facts'] = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM cases")
        stats['total_cases'] = cursor.fetchone()[0]
        
        conn.close()
        return stats