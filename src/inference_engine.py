"""
Inference Engine for Legal Advisory Expert System
=================================================

This module implements the rule-based reasoning system for legal advice.
It processes user queries, applies legal rules, and generates recommendations.
"""

from typing import Dict, List, Any, Tuple, Set
from dataclasses import dataclass
import re
from collections import defaultdict
from enum import Enum
import spacy

nlp = spacy.load("en_core_web_md")

from knowledge_base import KnowledgeBase, LegalRule, LegalFact, LegalCase


class ConfidenceLevel(Enum):
    """Confidence levels for legal advice."""
    VERY_LOW = 0.2
    LOW = 0.4
    MEDIUM = 0.6
    HIGH = 0.8
    VERY_HIGH = 0.9


@dataclass
class UserQuery:
    """Represents a user's legal query."""
    query_id: str
    question: str
    facts: List[str]
    domain: str
    keywords: List[str]
    user_context: Dict[str, Any] = None


@dataclass
class LegalAdvice:
    """Represents the system's legal advice output."""
    query_id: str
    advice: str
    confidence: float
    reasoning: List[str]
    applicable_rules: List[LegalRule]
    relevant_cases: List[LegalCase]
    recommendations: List[str]
    disclaimers: List[str]
    next_steps: List[str]


@dataclass
class RuleMatch:
    """Represents a matched rule with its conditions satisfied."""
    rule: LegalRule
    matched_conditions: List[str]
    confidence_score: float
    evidence: List[str]


class InferenceEngine:
    """Main inference engine for legal reasoning."""
    
    def __init__(self, knowledge_base: KnowledgeBase):
        self.kb = knowledge_base
        self.working_memory: Dict[str, Any] = {}
        self.inference_chain: List[str] = []
        
        # Legal disclaimers
        self.standard_disclaimers = [
            "This advice is for informational purposes only and does not constitute legal advice.",
            "Please consult with a qualified attorney for specific legal guidance.",
            "Laws vary by jurisdiction and may have changed since this analysis.",
            "This system provides general guidance based on available information."
        ]
    
    def process_query(self, query: UserQuery) -> LegalAdvice:
        """Process a user query and generate legal advice."""
        self.working_memory.clear()
        self.inference_chain.clear()
        
        # Store query facts in working memory
        self._load_query_facts(query)
        
        # Find applicable rules
        applicable_rules = self._find_applicable_rules(query)
        print(f"Found {len(applicable_rules)} applicable rules.")
        print([rule.name for rule in applicable_rules])
        
        # Apply forward chaining
        rule_matches = self._forward_chaining(applicable_rules, query.facts)

        print(f"Derived {len(rule_matches)} rule matches.")
        print([f"{rm.rule.name} (confidence: {rm.confidence_score:.2f})" for rm in rule_matches])
        
        # Find relevant cases
        relevant_cases = self._find_relevant_cases(query)
        
        # Generate advice
        advice = self._generate_advice(query, rule_matches, relevant_cases)
        
        return advice
    
    def _load_query_facts(self, query: UserQuery):
        """Load query facts into working memory."""
        for i, fact in enumerate(query.facts):
            fact_key = f"user_fact_{i}"
            self.working_memory[fact_key] = {
                'statement': fact,
                'confidence': 1.0,
                'source': 'user_input'
            }
    
    def _find_applicable_rules(self, query: UserQuery) -> List[LegalRule]:
        """Find rules applicable to the user's query."""
        # Get rules from the same domain
        domain_rules = self.kb.get_rules_by_domain(query.domain)

        # print(domain_rules)
        
        applicable_rules = []
        query_text = query.question.lower()
        query_facts_text = ' '.join(query.facts).lower()
        combined_text = f"{query_text} {query_facts_text}"
        
        for rule in domain_rules:
            # Check if rule is relevant based on keywords and content
            rule_relevance = self._calculate_rule_relevance(rule, combined_text, query.keywords)
            print(rule_relevance)
            if rule_relevance > 0.2:  # Lowered threshold for relevance
                applicable_rules.append(rule)
        

        # print(f"Applicable rules found: {[rule.name for rule in applicable_rules]}")
        # Sort by priority and confidence
        applicable_rules.sort(key=lambda r: (r.priority, r.confidence), reverse=True)
        
        return applicable_rules
    
    def _calculate_rule_relevance(self, rule: LegalRule, query_text: str, keywords: List[str]) -> float:
        """Calculate how relevant a rule is to the query."""
        relevance_score = 0.0
        
        # Check if rule conditions match query content
        for condition in rule.conditions:
            condition_lower = condition.lower()
            if any(word in condition_lower for word in query_text.split()):
                relevance_score += 0.2
        
        # Check keyword overlap
        rule_text = f"{rule.name} {rule.conclusion} {' '.join(rule.conditions)}".lower()
        keyword_matches = sum(1 for keyword in keywords if keyword.lower() in rule_text)
        relevance_score += (keyword_matches / max(len(keywords), 1)) * 0.5
        
        # Check conclusion relevance
        conclusion_lower = rule.conclusion.lower()
        if any(word in conclusion_lower for word in query_text.split()):
            relevance_score += 0.3
        
        return min(relevance_score, 1.0)
    
    def _forward_chaining(self, rules: List[LegalRule], user_facts: List[str]) -> List[RuleMatch]:
        """Apply forward chaining to derive conclusions."""
        rule_matches = []
        facts_lower = [fact.lower() for fact in user_facts]
        
        for rule in rules:
            matched_conditions = []
            evidence = []
            total_confidence = 0.0
            
            # Check each condition of the rule
            for condition in rule.conditions:
                condition_lower = condition.lower()
                condition_satisfied = False
                
                # Check against user facts
                for i, user_fact in enumerate(facts_lower):
                    # similarity = self._calculate_text_similarity(condition_lower, user_fact)
                    doc1 = nlp(condition_lower)
                    doc2 = nlp(user_fact)

                    similarity=doc1.similarity(doc2)
                    print(f"Comparing condition '{condition_lower}' with user fact '{user_fact}': similarity {similarity:.2f}")
                    if similarity > 0.5:  # Lowered threshold for condition satisfaction
                        matched_conditions.append(condition)
                        evidence.append(f"User stated: {user_facts[i]}")
                        condition_satisfied = True
                        total_confidence += similarity
                        break
                
                # Check against derived facts in working memory
                if not condition_satisfied:
                    for fact_key, fact_data in self.working_memory.items():
                        if 'derived' in fact_key:
                            fact_text = fact_data['statement'].lower()
                            # similarity = self._calculate_text_similarity(condition_lower, fact_text)
                            doc1 = nlp(condition_lower)
                            doc2 = nlp(fact_text)

                            similarity=doc1.similarity(doc2)
                            if similarity > 0.5:  # Lowered threshold here too
                                matched_conditions.append(condition)
                                evidence.append(f"Derived from: {fact_data['statement']}")
                                condition_satisfied = True
                                total_confidence += similarity * fact_data['confidence']
                                break
            
            # If enough conditions are satisfied, create rule match
            satisfaction_ratio = len(matched_conditions) / len(rule.conditions)
            if satisfaction_ratio >= 0.5:  # At least 50% of conditions met
                confidence_score = (total_confidence / len(rule.conditions)) * rule.confidence
                
                rule_match = RuleMatch(
                    rule=rule,
                    matched_conditions=matched_conditions,
                    confidence_score=confidence_score,
                    evidence=evidence
                )
                rule_matches.append(rule_match)
                
                # Add conclusion to working memory
                derived_fact_key = f"derived_fact_{len(self.working_memory)}"
                self.working_memory[derived_fact_key] = {
                    'statement': rule.conclusion,
                    'confidence': confidence_score,
                    'source': f"Rule: {rule.name}",
                    'derived': True
                }
                
                self.inference_chain.append(
                    f"Applied rule '{rule.name}': {rule.conclusion} (confidence: {confidence_score:.2f})"
                )
        
        return sorted(rule_matches, key=lambda rm: rm.confidence_score, reverse=True)
    
    def _calculate_text_similarity(self, text1: str, text2: str) -> float:
        """Calculate similarity between two text strings with multiple matching strategies."""
        # Normalize texts
        text1 = text1.lower().strip()
        text2 = text2.lower().strip()
        
        # Exact match gets full score
        if text1 == text2:
            return 1.0
        
        # Check for substring containment (very lenient)
        if text1 in text2 or text2 in text1:
            return 0.9
        
        # Comprehensive legal phrase normalization
        legal_equivalents = [
            # Existence phrases
            (['there is', 'there was', 'there exists', 'there existed', 'there has been', 'exists'], 'EXISTS'),
            (['has', 'have', 'had', 'having', 'possess', 'possesses', 'possessed'], 'HAS'),
            
            # Contract terms
            (['contract exists', 'contract is valid', 'valid contract', 'contract formed', 'contract was formed'], 'CONTRACT_VALID'),
            (['breach of contract', 'contract breached', 'breached contract', 'contract violation'], 'CONTRACT_BREACH'),
            (['offer made', 'offer was made', 'made an offer', 'extended offer'], 'OFFER_MADE'),
            (['accepted', 'acceptance', 'agreed to', 'consented to'], 'ACCEPTED'),
            
            # Party actions
            (['party has', 'party had', 'parties have', 'parties had', 'party possesses'], 'PARTY_HAS'),
            (['defendant committed', 'defendant did commit', 'defendant has committed', 'defendant performed'], 'DEFENDANT_ACT'),
            (['plaintiff suffered', 'plaintiff has suffered', 'plaintiff sustained', 'plaintiff experienced'], 'PLAINTIFF_SUFFERED'),
            
            # Legal duties and obligations
            (['duty of care', 'duty to', 'obligation to', 'responsible for', 'liable for'], 'DUTY'),
            (['breach', 'breached', 'violation', 'violated', 'failed to perform'], 'BREACH'),
            (['damage', 'damages', 'injury', 'injuries', 'harm', 'loss', 'losses'], 'DAMAGES'),
            
            # Employment terms
            (['employee', 'worker', 'staff member', 'personnel'], 'EMPLOYEE'),
            (['employer', 'company', 'business', 'organization'], 'EMPLOYER'),
            (['fired', 'terminated', 'discharged', 'dismissed', 'let go'], 'TERMINATED'),
            
            # Criminal terms
            (['committed crime', 'committed offense', 'performed act', 'engaged in'], 'COMMITTED'),
            (['guilty', 'liable', 'responsible', 'culpable', 'at fault'], 'GUILTY'),
            (['intent', 'intentional', 'knowingly', 'willfully', 'deliberately'], 'INTENT'),
            
            # Property terms
            (['owns', 'owned', 'ownership', 'possesses property', 'has title'], 'OWNS'),
            (['property', 'real estate', 'land', 'premises', 'asset'], 'PROPERTY'),
        ]
        
        # Apply normalization
        normalized_text1 = text1
        normalized_text2 = text2
        
        for equivalents, replacement in legal_equivalents:
            for phrase in equivalents:
                normalized_text1 = normalized_text1.replace(phrase, replacement)
                normalized_text2 = normalized_text2.replace(phrase, replacement)
        
        # Check normalized match
        if normalized_text1 == normalized_text2:
            return 0.95
        
        # Check if normalized texts are substrings
        if normalized_text1 in normalized_text2 or normalized_text2 in normalized_text1:
            return 0.85
        
        # Extract all meaningful words (3+ characters)
        words1_all = re.findall(r'\b\w{3,}\b', normalized_text1)
        words2_all = re.findall(r'\b\w{3,}\b', normalized_text2)
        
        if not words1_all or not words2_all:
            return 0.0
        
        # Keep stop words less aggressive - only remove truly meaningless ones
        minimal_stop_words = {'the', 'and', 'but', 'for', 'not', 'with', 'from', 'this', 'that'}
        
        words1 = [w for w in words1_all if w not in minimal_stop_words]
        words2 = [w for w in words2_all if w not in minimal_stop_words]
        
        # If all words filtered out, use original
        if not words1:
            words1 = words1_all
        if not words2:
            words2 = words2_all
        
        words1_set = set(words1)
        words2_set = set(words2)
        
        # Strategy 1: Exact word overlap (Jaccard similarity)
        intersection = words1_set.intersection(words2_set)
        union = words1_set.union(words2_set)
        jaccard_similarity = len(intersection) / len(union) if union else 0.0
        
        # Strategy 2: Partial word matching (stem-like matching)
        partial_matches = 0
        for w1 in words1:
            for w2 in words2:
                # Check if one word is substring of another (handles plural, tense variations)
                if len(w1) >= 4 and len(w2) >= 4:
                    if w1[:4] == w2[:4] or w1 in w2 or w2 in w1:
                        partial_matches += 1
                        break
        
        partial_similarity = partial_matches / max(len(words1), len(words2)) if words1 or words2 else 0.0
        
        # Strategy 3: Key legal term matching with expanded terms
        key_legal_terms = {
            # Core contract terms
            'offer', 'acceptance', 'consideration', 'capacity', 'contract', 'breach', 'agreement',
            'obligation', 'performance', 'promise', 'terms', 'clause', 'provision',
            
            # Tort terms
            'duty', 'negligence', 'liable', 'damages', 'injury', 'harm', 'causation', 'proximate',
            'reasonable', 'care', 'standard', 'fault', 'tort', 'wrongful',
            
            # Criminal terms
            'criminal', 'intent', 'actus', 'reus', 'mens', 'guilty', 'offense', 'crime',
            'defendant', 'accused', 'perpetrator', 'weapon', 'violence', 'theft',
            
            # Civil procedure terms
            'plaintiff', 'defendant', 'court', 'judge', 'jury', 'evidence', 'witness',
            'lawsuit', 'complaint', 'claim', 'relief', 'remedy',
            
            # Employment terms
            'employment', 'employee', 'employer', 'workplace', 'discrimination', 'harassment',
            'termination', 'fired', 'wage', 'salary', 'benefits', 'leave',
            
            # Property terms
            'property', 'real', 'estate', 'land', 'ownership', 'possession', 'title',
            'landlord', 'tenant', 'lease', 'rent', 'eviction',
            
            # Family law terms
            'divorce', 'custody', 'child', 'support', 'marriage', 'spouse', 'alimony',
            'visitation', 'parent', 'guardian'
        }
        
        key_terms_1 = words1_set.intersection(key_legal_terms)
        key_terms_2 = words2_set.intersection(key_legal_terms)
        key_term_overlap = len(key_terms_1.intersection(key_terms_2))
        
        # Calculate key term similarity
        key_term_total = len(key_terms_1.union(key_terms_2))
        key_term_similarity = (key_term_overlap / key_term_total) if key_term_total > 0 else 0.0
        
        # Strategy 4: Check for any common significant words
        common_words_count = len(intersection)
        any_common_words = common_words_count > 0
        
        # Combined scoring with weights favoring flexibility
        scores = []
        
        # Weight Jaccard similarity (exact matches)
        if jaccard_similarity > 0:
            scores.append(jaccard_similarity * 0.4)
        
        # Weight partial/fuzzy matching more heavily
        if partial_similarity > 0:
            scores.append(partial_similarity * 0.5)
        
        # Weight key legal terms heavily
        if key_term_similarity > 0:
            scores.append(key_term_similarity * 0.6)
        
        # Bonus for having ANY common words at all
        if any_common_words:
            scores.append(0.3)
        
        # Bonus for key legal term matches
        if key_term_overlap > 0:
            scores.append(min(key_term_overlap * 0.15, 0.4))
        
        # Calculate final score - use maximum to be lenient
        if scores:
            final_score = max(scores)
            
            # Additional boosts for multiple matching strategies
            if len(scores) >= 3:
                final_score = min(final_score * 1.2, 1.0)
            elif len(scores) >= 2:
                final_score = min(final_score * 1.1, 1.0)
            
            return min(final_score, 1.0)
        
        return 0.0
    
    def _find_relevant_cases(self, query: UserQuery) -> List[LegalCase]:
        """Find cases relevant to the user's query."""
        # Use query keywords and domain to find cases
        all_keywords = query.keywords + [word for word in query.question.split() if len(word) > 3]
        
        relevant_cases = self.kb.get_cases_by_keywords(all_keywords)
        
        # Filter by domain
        domain_cases = [case for case in relevant_cases if case.domain == query.domain]
        
        # If no domain-specific cases, include general cases
        if not domain_cases:
            domain_cases = relevant_cases[:5]  # Limit to top 5 general cases
        
        return domain_cases[:10]  # Limit to top 10 cases
    
    def _generate_advice(self, query: UserQuery, rule_matches: List[RuleMatch], 
                        relevant_cases: List[LegalCase]) -> LegalAdvice:
        """Generate final legal advice based on inference results."""
        
        # Build main advice from rule conclusions
        advice_parts = []
        reasoning = []
        recommendations = []
        
        if rule_matches:
            # Primary advice from highest confidence rules
            primary_rules = [rm for rm in rule_matches if rm.confidence_score > 0.6]
            
            if primary_rules:
                advice_parts.append("Based on the legal analysis:")
                for rm in primary_rules[:3]:  # Top 3 rules
                    advice_parts.append(f"• {rm.rule.conclusion}")
                    reasoning.append(
                        f"Rule '{rm.rule.name}' applies because: " + 
                        "; ".join(rm.evidence)
                    )
            else:
                advice_parts.append("The legal situation is complex with no clear-cut answers.")
        else:
            advice_parts.append("No specific legal rules directly apply to this situation.")
        
        # Add case law support
        if relevant_cases:
            advice_parts.append(f"\nRelevant precedents include:")
            for case in relevant_cases[:3]:  # Top 3 cases
                advice_parts.append(f"• {case.title}: {case.holding}")
                reasoning.append(f"Case {case.title} supports this analysis: {case.reasoning}")
        
        # Generate recommendations
        if rule_matches:
            high_confidence_rules = [rm for rm in rule_matches if rm.confidence_score > 0.7]
            for rm in high_confidence_rules:
                if "should" in rm.rule.conclusion.lower():
                    recommendations.append(rm.rule.conclusion)
                elif "must" in rm.rule.conclusion.lower():
                    recommendations.append(f"Important: {rm.rule.conclusion}")
        
        # Default recommendations
        recommendations.extend([
            "Gather all relevant documentation",
            "Consult with a qualified attorney for specific guidance",
            "Review applicable statutes and regulations",
            "Consider alternative dispute resolution if applicable"
        ])
        
        # Next steps
        next_steps = [
            "Document all relevant facts and evidence",
            "Research jurisdiction-specific laws",
            "Seek professional legal consultation",
            "Consider time limitations and deadlines"
        ]
        
        # Calculate overall confidence
        if rule_matches:
            overall_confidence = sum(rm.confidence_score for rm in rule_matches) / len(rule_matches)
        else:
            overall_confidence = 0.3  # Low confidence when no rules match
        
        # Add reasoning from inference chain
        reasoning.extend(self.inference_chain)
        
        return LegalAdvice(
            query_id=query.query_id,
            advice="\n".join(advice_parts),
            confidence=min(overall_confidence, 0.95),  # Cap at 95%
            reasoning=reasoning,
            applicable_rules=[rm.rule for rm in rule_matches],
            relevant_cases=relevant_cases,
            recommendations=list(set(recommendations)),  # Remove duplicates
            disclaimers=self.standard_disclaimers,
            next_steps=next_steps
        )
    
    def explain_reasoning(self, advice: LegalAdvice) -> str:
        """Generate a detailed explanation of the reasoning process."""
        explanation = ["Legal Reasoning Process:", "=" * 30, ""]
        
        explanation.append("1. APPLICABLE RULES:")
        if advice.applicable_rules:
            for i, rule in enumerate(advice.applicable_rules, 1):
                explanation.append(f"   {i}. {rule.name} (Domain: {rule.domain})")
                explanation.append(f"      Conclusion: {rule.conclusion}")
                explanation.append(f"      Confidence: {rule.confidence}")
                explanation.append("")
        else:
            explanation.append("   No specific rules found applicable.")
            explanation.append("")
        
        explanation.append("2. INFERENCE STEPS:")
        for step in advice.reasoning:
            explanation.append(f"   • {step}")
        explanation.append("")
        
        explanation.append("3. SUPPORTING CASES:")
        if advice.relevant_cases:
            for case in advice.relevant_cases[:3]:
                explanation.append(f"   • {case.title} ({case.year})")
                explanation.append(f"     Holding: {case.holding}")
                explanation.append("")
        else:
            explanation.append("   No directly relevant cases found.")
            explanation.append("")
        
        explanation.append(f"4. OVERALL CONFIDENCE: {advice.confidence:.1%}")
        
        return "\n".join(explanation)
    
    def get_working_memory_state(self) -> Dict[str, Any]:
        """Get the current state of working memory."""
        return self.working_memory.copy()
    
    def clear_working_memory(self):
        """Clear the working memory for a fresh inference."""
        self.working_memory.clear()
        self.inference_chain.clear()


class QueryProcessor:
    """Helper class to process and structure user queries."""
    
    @staticmethod
    def extract_facts_from_text(text: str) -> List[str]:
        """Extract factual statements from user input."""
        # Simple fact extraction - can be enhanced with NLP
        sentences = re.split(r'[.!?]+', text)
        facts = []
        
        fact_indicators = [
            'i have', 'i am', 'i did', 'i was', 'my', 'the contract', 
            'the defendant', 'the plaintiff', 'there was', 'it happened'
        ]
        
        for sentence in sentences:
            sentence = sentence.strip().lower()
            if any(indicator in sentence for indicator in fact_indicators):
                facts.append(sentence.capitalize())
        
        return facts
    
    @staticmethod
    def extract_keywords(text: str) -> List[str]:
        """Extract legal keywords from user input."""
        legal_keywords = [
            'contract', 'breach', 'negligence', 'liability', 'damages', 'tort',
            'criminal', 'civil', 'property', 'employment', 'divorce', 'custody',
            'defendant', 'plaintiff', 'court', 'judge', 'jury', 'evidence',
            'statute', 'law', 'legal', 'attorney', 'lawyer', 'sue', 'lawsuit'
        ]
        
        text_lower = text.lower()
        found_keywords = []
        
        for keyword in legal_keywords:
            if keyword in text_lower:
                found_keywords.append(keyword)
        
        # Add other significant words (longer than 4 characters)
        words = re.findall(r'\b\w{5,}\b', text_lower)
        found_keywords.extend(words[:10])  # Limit additional keywords
        
        return list(set(found_keywords))  # Remove duplicates
    
    @staticmethod
    def determine_domain(text: str, keywords: List[str]) -> str:
        """Determine the legal domain based on text and keywords."""
        domain_patterns = {
            'criminal': ['criminal', 'crime', 'arrest', 'police', 'charges', 'felony', 'misdemeanor'],
            'contract': ['contract', 'agreement', 'breach', 'performance', 'obligation'],
            'tort': ['negligence', 'liability', 'damages', 'injury', 'accident', 'tort'],
            'family': ['divorce', 'custody', 'marriage', 'child', 'alimony', 'family'],
            'employment': ['employment', 'workplace', 'fired', 'discrimination', 'salary', 'worker'],
            'property': ['property', 'real estate', 'landlord', 'tenant', 'lease', 'ownership'],
            'civil': ['civil', 'plaintiff', 'defendant', 'lawsuit', 'court', 'legal action']
        }
        
        text_lower = text.lower()
        keyword_text = ' '.join(keywords).lower()
        combined_text = f"{text_lower} {keyword_text}"
        
        domain_scores = {}
        for domain, patterns in domain_patterns.items():
            score = sum(1 for pattern in patterns if pattern in combined_text)
            if score > 0:
                domain_scores[domain] = score
        
        if domain_scores:
            return max(domain_scores, key=domain_scores.get)
        else:
            return 'general'  # Default domain