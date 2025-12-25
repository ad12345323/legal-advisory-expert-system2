"""
Document Processor for Legal Advisory Expert System
==================================================

This module handles legal document processing including:
- Text extraction from various document formats
- Legal document analysis and classification
- Key information extraction
- Document summarization
"""

import re
import docx
import PyPDF2
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from io import BytesIO
import nltk
from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.corpus import stopwords
from nltk.chunk import ne_chunk
from nltk.tag import pos_tag
from collections import Counter
import json


@dataclass
class DocumentInfo:
    """Information extracted from a legal document."""
    file_name: str
    document_type: str
    page_count: int
    word_count: int
    key_entities: List[str]
    summary: str
    legal_concepts: List[str]
    dates: List[str]
    parties: List[str]
    jurisdiction: Optional[str]
    case_numbers: List[str]


@dataclass
class DocumentAnalysis:
    """Analysis results for a legal document."""
    document_info: DocumentInfo
    extracted_text: str
    key_paragraphs: List[str]
    legal_issues: List[str]
    recommendations: List[str]
    confidence: float


class DocumentProcessor:
    """Main document processing class for legal documents."""
    
    def __init__(self):
        self._download_nltk_data()
        
        # Legal document type patterns
        self.document_patterns = {
            'contract': [
                r'agreement', r'contract', r'terms and conditions',
                r'whereas', r'party of the first part', r'consideration'
            ],
            'complaint': [
                r'complaint', r'plaintiff', r'defendant', r'cause of action',
                r'jurisdiction', r'venue', r'prayer for relief'
            ],
            'motion': [
                r'motion', r'respectfully moves', r'court', r'order',
                r'whereas', r'relief', r'good cause'
            ],
            'brief': [
                r'brief', r'argument', r'statement of facts',
                r'legal standard', r'conclusion', r'respectfully submitted'
            ],
            'statute': [
                r'statute', r'section', r'subsection', r'enacted',
                r'legislative', r'code', r'chapter'
            ],
            'judgment': [
                r'judgment', r'order', r'decree', r'court finds',
                r'it is ordered', r'adjudged', r'decreed'
            ]
        }
        
        # Legal concept patterns
        self.legal_concepts = {
            'negligence': [r'negligence', r'duty of care', r'breach of duty', r'causation'],
            'contract_law': [r'offer', r'acceptance', r'consideration', r'breach'],
            'criminal_law': [r'mens rea', r'actus reus', r'intent', r'criminal'],
            'property_law': [r'ownership', r'possession', r'title', r'deed'],
            'tort_law': [r'tort', r'damages', r'liability', r'injury'],
            'constitutional_law': [r'constitutional', r'amendment', r'due process', r'equal protection']
        }
        
        # Jurisdiction patterns
        self.jurisdiction_patterns = [
            r'united states district court',
            r'state of \w+',
            r'supreme court',
            r'court of appeals',
            r'federal court',
            r'bankruptcy court'
        ]
    
    def _download_nltk_data(self):
        """Download required NLTK data."""
        try:
            # Try to find the data, download if not found
            try:
                nltk.data.find('tokenizers/punkt')
            except LookupError:
                nltk.download('punkt')
            
            try:
                nltk.data.find('tokenizers/punkt_tab')
            except LookupError:
                nltk.download('punkt_tab')
            
            try:
                nltk.data.find('corpora/stopwords')
            except LookupError:
                nltk.download('stopwords')
            
            # Try newer English-specific models first, fall back to older ones
            try:
                nltk.data.find('taggers/averaged_perceptron_tagger_eng')
            except LookupError:
                try:
                    nltk.download('averaged_perceptron_tagger_eng')
                except:
                    nltk.download('averaged_perceptron_tagger')
            
            try:
                nltk.data.find('chunkers/maxent_ne_chunker')
            except LookupError:
                nltk.download('maxent_ne_chunker')
            
            try:
                nltk.data.find('corpora/words')
            except LookupError:
                nltk.download('words')
                
        except Exception as e:
            print(f"Warning: Could not download NLTK data: {e}")
            # Continue anyway, fallback methods will be used
    
    def process_document(self, file_path: str) -> DocumentAnalysis:
        """Process a legal document and extract key information."""
        file_path = Path(file_path)
        
        # Extract text based on file type
        if file_path.suffix.lower() == '.pdf':
            extracted_text = self._extract_pdf_text(file_path)
        elif file_path.suffix.lower() in ['.docx', '.doc']:
            extracted_text = self._extract_docx_text(file_path)
        elif file_path.suffix.lower() == '.txt':
            extracted_text = self._extract_txt_text(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_path.suffix}")
        
        # Analyze document
        document_info = self._analyze_document(file_path.name, extracted_text)
        key_paragraphs = self._extract_key_paragraphs(extracted_text)
        legal_issues = self._identify_legal_issues(extracted_text)
        recommendations = self._generate_recommendations(document_info, legal_issues)
        
        # Calculate confidence based on analysis completeness
        confidence = self._calculate_analysis_confidence(document_info, legal_issues)
        
        return DocumentAnalysis(
            document_info=document_info,
            extracted_text=extracted_text,
            key_paragraphs=key_paragraphs,
            legal_issues=legal_issues,
            recommendations=recommendations,
            confidence=confidence
        )
    
    def process_document_from_bytes(self, file_bytes: bytes, filename: str) -> DocumentAnalysis:
        """Process a document from byte data (for web uploads)."""
        file_obj = BytesIO(file_bytes)
        
        if filename.lower().endswith('.pdf'):
            extracted_text = self._extract_pdf_text_from_bytes(file_obj)
        elif filename.lower().endswith(('.docx', '.doc')):
            extracted_text = self._extract_docx_text_from_bytes(file_obj)
        else:
            # Assume text file
            extracted_text = file_bytes.decode('utf-8', errors='ignore')
        
        # Analyze document
        document_info = self._analyze_document(filename, extracted_text)
        key_paragraphs = self._extract_key_paragraphs(extracted_text)
        legal_issues = self._identify_legal_issues(extracted_text)
        recommendations = self._generate_recommendations(document_info, legal_issues)
        
        confidence = self._calculate_analysis_confidence(document_info, legal_issues)
        
        return DocumentAnalysis(
            document_info=document_info,
            extracted_text=extracted_text,
            key_paragraphs=key_paragraphs,
            legal_issues=legal_issues,
            recommendations=recommendations,
            confidence=confidence
        )
    
    def _extract_pdf_text(self, file_path: Path) -> str:
        """Extract text from PDF file."""
        text = ""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
        except Exception as e:
            raise ValueError(f"Error reading PDF: {e}")
        
        return text.strip()
    
    def _extract_pdf_text_from_bytes(self, file_obj: BytesIO) -> str:
        """Extract text from PDF bytes."""
        text = ""
        try:
            pdf_reader = PyPDF2.PdfReader(file_obj)
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
        except Exception as e:
            raise ValueError(f"Error reading PDF: {e}")
        
        return text.strip()
    
    def _extract_docx_text(self, file_path: Path) -> str:
        """Extract text from DOCX file."""
        try:
            doc = docx.Document(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text.strip()
        except Exception as e:
            raise ValueError(f"Error reading DOCX: {e}")
    
    def _extract_docx_text_from_bytes(self, file_obj: BytesIO) -> str:
        """Extract text from DOCX bytes."""
        try:
            doc = docx.Document(file_obj)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text.strip()
        except Exception as e:
            raise ValueError(f"Error reading DOCX: {e}")
    
    def _extract_txt_text(self, file_path: Path) -> str:
        """Extract text from TXT file."""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read().strip()
        except Exception as e:
            raise ValueError(f"Error reading TXT: {e}")
    
    def _analyze_document(self, filename: str, text: str) -> DocumentInfo:
        """Analyze document content and extract metadata."""
        # Basic statistics
        word_count = len(text.split())
        page_count = max(1, text.count('\f') + 1)  # Form feed indicates page break
        
        # Determine document type
        document_type = self._classify_document_type(text)
        
        # Extract entities
        key_entities = self._extract_named_entities(text)
        
        # Extract legal concepts
        legal_concepts = self._extract_legal_concepts(text)
        
        # Extract dates
        dates = self._extract_dates(text)
        
        # Extract parties
        parties = self._extract_parties(text)
        
        # Extract jurisdiction
        jurisdiction = self._extract_jurisdiction(text)
        
        # Extract case numbers
        case_numbers = self._extract_case_numbers(text)
        
        # Generate summary
        summary = self._generate_summary(text)
        
        return DocumentInfo(
            file_name=filename,
            document_type=document_type,
            page_count=page_count,
            word_count=word_count,
            key_entities=key_entities,
            summary=summary,
            legal_concepts=legal_concepts,
            dates=dates,
            parties=parties,
            jurisdiction=jurisdiction,
            case_numbers=case_numbers
        )
    
    def _classify_document_type(self, text: str) -> str:
        """Classify the type of legal document."""
        text_lower = text.lower()
        
        type_scores = {}
        for doc_type, patterns in self.document_patterns.items():
            score = sum(1 for pattern in patterns if re.search(pattern, text_lower, re.IGNORECASE))
            if score > 0:
                type_scores[doc_type] = score
        
        if type_scores:
            return max(type_scores, key=type_scores.get)
        else:
            return 'general_legal_document'
    
    def _extract_named_entities(self, text: str) -> List[str]:
        """Extract named entities from text."""
        entities = []
        
        try:
            # Tokenize and tag
            tokens = word_tokenize(text)
            pos_tags = pos_tag(tokens)
            chunks = ne_chunk(pos_tags, binary=False)
            
            # Extract entities
            for chunk in chunks:
                if hasattr(chunk, 'label'):
                    entity = ' '.join([token for token, pos in chunk.leaves()])
                    entities.append(f"{entity} ({chunk.label()})")
        except Exception as e:
            print(f"NLTK entity extraction failed: {e}, using fallback method")
            # Fallback: use simple regex patterns
            entities.extend(self._extract_entities_regex(text))
        
        return list(set(entities))  # Remove duplicates
    
    def _extract_entities_regex(self, text: str) -> List[str]:
        """Extract entities using regex patterns as fallback."""
        entities = []
        
        # Names (capitalized words)
        names = re.findall(r'\b[A-Z][a-z]+ [A-Z][a-z]+\b', text)
        entities.extend([f"{name} (PERSON)" for name in names[:10]])
        
        # Organizations
        org_patterns = [r'\b\w+ Inc\.', r'\b\w+ LLC', r'\b\w+ Corp\.', r'\b\w+ Company']
        for pattern in org_patterns:
            orgs = re.findall(pattern, text)
            entities.extend([f"{org} (ORGANIZATION)" for org in orgs])
        
        return entities
    
    def _extract_legal_concepts(self, text: str) -> List[str]:
        """Extract legal concepts mentioned in the text."""
        concepts = []
        text_lower = text.lower()
        
        for concept, patterns in self.legal_concepts.items():
            for pattern in patterns:
                if re.search(pattern, text_lower, re.IGNORECASE):
                    concepts.append(concept)
                    break
        
        return concepts
    
    def _extract_dates(self, text: str) -> List[str]:
        """Extract dates from the text."""
        date_patterns = [
            r'\b\d{1,2}/\d{1,2}/\d{4}\b',  # MM/DD/YYYY
            r'\b\d{1,2}-\d{1,2}-\d{4}\b',  # MM-DD-YYYY
            r'\b\w+ \d{1,2}, \d{4}\b',     # Month DD, YYYY
            r'\b\d{1,2} \w+ \d{4}\b'       # DD Month YYYY
        ]
        
        dates = []
        for pattern in date_patterns:
            matches = re.findall(pattern, text)
            dates.extend(matches)
        
        return list(set(dates))
    
    def _extract_parties(self, text: str) -> List[str]:
        """Extract party names from legal documents."""
        parties = []
        
        # Common party patterns
        party_patterns = [
            r'Plaintiff,?\s+([A-Z][^,\n]+?)(?:,|\s+v\.)',
            r'Defendant,?\s+([A-Z][^,\n]+?)(?:,|\.|$)',
            r'([A-Z][^,\n]+?)\s+v\.\s+([A-Z][^,\n]+)',
            r'Party of the first part[:\s]+([A-Z][^,\n]+)',
            r'Party of the second part[:\s]+([A-Z][^,\n]+)'
        ]
        
        for pattern in party_patterns:
            matches = re.findall(pattern, text, re.MULTILINE)
            if isinstance(matches[0], tuple) if matches else False:
                parties.extend([match for group in matches for match in group])
            else:
                parties.extend(matches)
        
        # Clean up party names
        cleaned_parties = []
        for party in parties:
            party = party.strip().rstrip(',').rstrip('.')
            if len(party) > 2 and party not in cleaned_parties:
                cleaned_parties.append(party)
        
        return cleaned_parties[:10]  # Limit to 10 parties
    
    def _extract_jurisdiction(self, text: str) -> Optional[str]:
        """Extract jurisdiction information."""
        for pattern in self.jurisdiction_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(0)
        
        return None
    
    def _extract_case_numbers(self, text: str) -> List[str]:
        """Extract case numbers and docket numbers."""
        case_patterns = [
            r'Case No\.?\s+([A-Z0-9-]+)',
            r'Docket No\.?\s+([A-Z0-9-]+)',
            r'Civil Action No\.?\s+([A-Z0-9-]+)',
            r'Criminal Case No\.?\s+([A-Z0-9-]+)'
        ]
        
        case_numbers = []
        for pattern in case_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            case_numbers.extend(matches)
        
        return list(set(case_numbers))
    
    def _generate_summary(self, text: str, max_sentences: int = 3) -> str:
        """Generate a summary of the document."""
        try:
            sentences = sent_tokenize(text)
        except Exception as e:
            print(f"NLTK sentence tokenization failed: {e}, using fallback")
            # Fallback: split by periods and common sentence endings
            sentences = re.split(r'[.!?]+', text)
            sentences = [s.strip() for s in sentences if s.strip()]
        
        if len(sentences) <= max_sentences:
            return ' '.join(sentences)
        
        # Simple extractive summarization
        # Score sentences based on word frequency
        try:
            words = word_tokenize(text.lower())
            stop_words = set(stopwords.words('english'))
        except Exception as e:
            print(f"NLTK word processing failed: {e}, using fallback")
            # Fallback: simple word splitting and common stop words
            words = text.lower().split()
            stop_words = set(['the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were'])
        
        words = [word for word in words if word.isalnum() and word not in stop_words]
        
        word_freq = Counter(words)
        
        sentence_scores = {}
        for sentence in sentences:
            try:
                words_in_sentence = word_tokenize(sentence.lower())
            except:
                words_in_sentence = sentence.lower().split()
            
            score = 0
            word_count = 0
            
            for word in words_in_sentence:
                if word in word_freq:
                    score += word_freq[word]
                    word_count += 1
            
            if word_count > 0:
                sentence_scores[sentence] = score / word_count
        
        # Get top sentences
        top_sentences = sorted(sentence_scores.items(), key=lambda x: x[1], reverse=True)
        summary_sentences = [sentence for sentence, score in top_sentences[:max_sentences]]
        
        return ' '.join(summary_sentences)
    
    def _extract_key_paragraphs(self, text: str) -> List[str]:
        """Extract key paragraphs that contain important legal content."""
        paragraphs = text.split('\n\n')
        key_paragraphs = []
        
        important_indicators = [
            'whereas', 'therefore', 'court finds', 'it is ordered',
            'plaintiff alleges', 'defendant', 'cause of action',
            'in conclusion', 'for the foregoing reasons'
        ]
        
        for paragraph in paragraphs:
            if len(paragraph.strip()) > 50:  # Ignore very short paragraphs
                paragraph_lower = paragraph.lower()
                if any(indicator in paragraph_lower for indicator in important_indicators):
                    key_paragraphs.append(paragraph.strip())
        
        return key_paragraphs[:5]  # Limit to 5 key paragraphs
    
    def _identify_legal_issues(self, text: str) -> List[str]:
        """Identify legal issues present in the document."""
        issues = []
        text_lower = text.lower()
        
        issue_patterns = {
            'Breach of Contract': [r'breach of contract', r'material breach', r'contract violation'],
            'Negligence': [r'negligence', r'duty of care', r'breach of duty'],
            'Constitutional Violation': [r'constitutional', r'due process', r'equal protection'],
            'Employment Discrimination': [r'discrimination', r'wrongful termination', r'harassment'],
            'Property Dispute': [r'property dispute', r'boundary', r'easement', r'title'],
            'Criminal Charges': [r'criminal', r'felony', r'misdemeanor', r'charges'],
            'Family Law': [r'divorce', r'custody', r'child support', r'alimony'],
            'Personal Injury': [r'personal injury', r'accident', r'damages', r'medical expenses']
        }
        
        for issue, patterns in issue_patterns.items():
            if any(re.search(pattern, text_lower) for pattern in patterns):
                issues.append(issue)
        
        return issues
    
    def _generate_recommendations(self, doc_info: DocumentInfo, legal_issues: List[str]) -> List[str]:
        """Generate recommendations based on document analysis."""
        recommendations = []
        
        # General recommendations based on document type
        if doc_info.document_type == 'contract':
            recommendations.extend([
                "Review all terms and conditions carefully",
                "Verify that consideration is adequate",
                "Check for any ambiguous language",
                "Ensure all parties have capacity to contract"
            ])
        elif doc_info.document_type == 'complaint':
            recommendations.extend([
                "Verify that all elements of the cause of action are present",
                "Check jurisdiction and venue requirements",
                "Review statute of limitations",
                "Ensure proper service of process"
            ])
        
        # Recommendations based on legal issues
        for issue in legal_issues:
            if issue == 'Breach of Contract':
                recommendations.append("Document all communications regarding contract performance")
            elif issue == 'Negligence':
                recommendations.append("Gather evidence of duty, breach, causation, and damages")
            elif issue == 'Constitutional Violation':
                recommendations.append("Consider federal civil rights claims")
        
        # Default recommendations
        if not recommendations:
            recommendations.extend([
                "Consult with qualified legal counsel",
                "Gather and preserve relevant documentation",
                "Be aware of applicable statutes of limitations"
            ])
        
        return recommendations[:8]  # Limit to 8 recommendations
    
    def _calculate_analysis_confidence(self, doc_info: DocumentInfo, legal_issues: List[str]) -> float:
        """Calculate confidence level of the document analysis."""
        confidence = 0.0
        
        # Base confidence on successfully extracted information
        if doc_info.document_type != 'general_legal_document':
            confidence += 0.2
        
        if doc_info.parties:
            confidence += 0.2
        
        if doc_info.legal_concepts:
            confidence += 0.2
        
        if legal_issues:
            confidence += 0.2
        
        if doc_info.dates:
            confidence += 0.1
        
        if doc_info.jurisdiction:
            confidence += 0.1
        
        return min(confidence, 0.9)  # Cap at 90%
    
    def extract_contract_terms(self, text: str) -> Dict[str, Any]:
        """Extract specific contract terms and conditions."""
        terms = {
            'parties': [],
            'effective_date': None,
            'termination_date': None,
            'payment_terms': [],
            'obligations': [],
            'governing_law': None
        }
        
        # Extract contract-specific information
        text_lower = text.lower()
        
        # Payment terms
        payment_patterns = [
            r'payment[^.]*\$[\d,]+',
            r'monthly payment[^.]*',
            r'annual fee[^.]*',
            r'compensation[^.]*\$[\d,]+'
        ]
        
        for pattern in payment_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            terms['payment_terms'].extend(matches)
        
        # Governing law
        gov_law_match = re.search(r'governed by.*?laws of ([^,.]+)', text, re.IGNORECASE)
        if gov_law_match:
            terms['governing_law'] = gov_law_match.group(1)
        
        return terms