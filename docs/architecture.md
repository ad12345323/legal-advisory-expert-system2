# System Architecture and NLTK Error Resolution

## NLTK Troubleshooting Guide

### Common Error: `punkt_tab not found`

**Problem**: When using the document analysis feature, you may encounter:
```
Resource punkt_tab not found. Please use the NLTK Downloader to obtain the resource
```

**Solution**: Download all required NLTK packages by running:
```python
import nltk
nltk.download('punkt')
nltk.download('punkt_tab')
nltk.download('stopwords') 
nltk.download('averaged_perceptron_tagger_eng')
nltk.download('maxent_ne_chunker_tab')
nltk.download('words')
```

**Automatic Fix**: The system will automatically attempt to download missing packages, but you can manually run:
```bash
cd "/home/r/Desktop/code/Coding/iist projects/prj 2"
python -c "import nltk; nltk.download('punkt_tab')"
```

### System Fallbacks

If NLTK packages fail to load, the system uses fallback methods:
- **Text Tokenization**: Splits on punctuation and whitespace
- **Entity Extraction**: Uses regex patterns for names, dates, amounts
- **Summarization**: Basic frequency-based sentence scoring
- **Part-of-Speech**: Simplified pattern matching

The document analysis will continue working with reduced accuracy but won't crash.

---

# System Architecture Overview

The Legal Advisory Expert System is built using a modular architecture that separates concerns between data management, reasoning logic, and user interface.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                    User Interface Layer                         │
│                   (Streamlit Frontend)                          │
├─────────────────────────────────────────────────────────────────┤
│                  Application Logic Layer                        │
│  ┌─────────────┐  ┌─────────────────┐  ┌───────────────────┐   │
│  │ Document    │  │ Inference       │  │ Query             │   │
│  │ Processor   │  │ Engine          │  │ Processor         │   │
│  └─────────────┘  └─────────────────┘  └───────────────────┘   │
├─────────────────────────────────────────────────────────────────┤
│                   Data Access Layer                             │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │              Knowledge Base Manager                     │   │
│  └─────────────────────────────────────────────────────────┘   │
├─────────────────────────────────────────────────────────────────┤
│                    Data Storage Layer                           │
│  ┌─────────────┐  ┌─────────────────┐  ┌───────────────────┐   │
│  │ SQLite      │  │ JSON Files      │  │ Document Files    │   │
│  │ Database    │  │ (Sample Data)   │  │ (User Uploads)    │   │
│  └─────────────┘  └─────────────────┘  └───────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

## Component Details

### 1. Knowledge Base System (`knowledge_base.py`)

**Purpose**: Manages storage and retrieval of legal information

**Key Classes**:
- `KnowledgeBase`: Main manager class
- `LegalRule`: Represents legal rules with conditions and conclusions
- `LegalFact`: Represents factual legal information
- `LegalCase`: Represents case law and precedents

**Database Schema**:
```sql
-- Rules table
CREATE TABLE rules (
    rule_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    domain TEXT NOT NULL,
    conditions TEXT NOT NULL,  -- JSON array
    conclusion TEXT NOT NULL,
    confidence REAL NOT NULL,
    source TEXT,
    priority INTEGER DEFAULT 1
);

-- Facts table  
CREATE TABLE facts (
    fact_id TEXT PRIMARY KEY,
    statement TEXT NOT NULL,
    category TEXT NOT NULL,
    domain TEXT NOT NULL,
    confidence REAL NOT NULL,
    source TEXT
);

-- Cases table
CREATE TABLE cases (
    case_id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    court TEXT NOT NULL,
    year INTEGER NOT NULL,
    domain TEXT NOT NULL,
    facts TEXT NOT NULL,        -- JSON array
    legal_issues TEXT NOT NULL, -- JSON array
    holding TEXT NOT NULL,
    reasoning TEXT NOT NULL,
    citation TEXT NOT NULL,
    keywords TEXT NOT NULL      -- JSON array
);
```

### 2. Inference Engine (`inference_engine.py`)

**Purpose**: Implements rule-based legal reasoning

**Key Classes**:
- `InferenceEngine`: Main reasoning system
- `UserQuery`: Represents user legal queries
- `LegalAdvice`: Represents system output
- `RuleMatch`: Represents matched rules with evidence

**Reasoning Process**:
1. **Query Processing**: Extract facts and keywords from user input
2. **Rule Matching**: Find applicable legal rules based on domain and content
3. **Forward Chaining**: Apply rules to derive legal conclusions
4. **Case Matching**: Find relevant precedent cases
5. **Advice Generation**: Synthesize final legal guidance

**Confidence Calculation**:
- Rule confidence × condition satisfaction rate
- Weighted by rule priority
- Capped at 95% for safety

### 3. Document Processor (`document_processor.py`)

**Purpose**: Analyzes uploaded legal documents

**Key Classes**:
- `DocumentProcessor`: Main processing engine
- `DocumentInfo`: Extracted document metadata
- `DocumentAnalysis`: Complete analysis results

**Processing Pipeline**:
1. **Text Extraction**: PDF, DOCX, TXT format support
2. **Document Classification**: Identify document type
3. **Entity Extraction**: Names, organizations, dates
4. **Concept Identification**: Legal concepts and issues
5. **Summary Generation**: Key paragraph extraction
6. **Recommendation Generation**: Document-specific advice

### 4. Streamlit Frontend (`main.py`)

**Purpose**: Interactive web interface

**Key Classes**:
- `LegalAdvisoryApp`: Main application controller

**Pages**:
- **Legal Consultation**: Query interface and advice display
- **Document Analysis**: File upload and analysis results
- **Knowledge Base**: Rule and case management
- **Case Research**: Case search and exploration
- **System Analytics**: Usage statistics and performance

## Data Flow

### Legal Consultation Flow
```
User Input → Query Processing → Rule Matching → 
Forward Chaining → Case Matching → Advice Generation → 
Confidence Calculation → Results Display
```

### Document Analysis Flow
```
File Upload → Text Extraction → Document Classification →
Entity Extraction → Legal Issue Identification → 
Recommendation Generation → Results Display
```

## Security Considerations

### Data Privacy
- No persistent storage of user queries by default
- Document processing in memory only
- Optional session state storage (temporary)

### Input Validation
- File type validation for uploads
- Text length limits for queries
- SQL injection prevention through parameterized queries

### Error Handling
- Graceful degradation for missing dependencies
- User-friendly error messages
- Logging for debugging

## Performance Optimization

### Database Optimization
- Indexed searches on domain and keywords
- Connection pooling for concurrent users
- Efficient JSON storage for complex data

### Memory Management
- Lazy loading of large documents
- Caching of frequently accessed rules
- Garbage collection for processed documents

### Response Time Targets
- Simple queries: < 2 seconds
- Complex document analysis: < 10 seconds
- Knowledge base searches: < 1 second

## Scalability Considerations

### Horizontal Scaling
- Stateless design enables load balancing
- Database can be moved to PostgreSQL for production
- Document processing can be offloaded to workers

### Vertical Scaling
- Memory usage optimized for large knowledge bases
- CPU-intensive operations (NLP) can utilize multiple cores
- Storage requirements scale with knowledge base size

## API Design

### Internal API Structure
```python
# Knowledge Base API
kb.add_rule(rule: LegalRule) -> bool
kb.get_rules_by_domain(domain: str) -> List[LegalRule]
kb.search_knowledge(query: str) -> Dict[str, List]

# Inference Engine API
engine.process_query(query: UserQuery) -> LegalAdvice
engine.explain_reasoning(advice: LegalAdvice) -> str

# Document Processor API
processor.process_document(file_path: str) -> DocumentAnalysis
processor.extract_contract_terms(text: str) -> Dict[str, Any]
```

## Configuration Management

### Environment Variables
```bash
# Database configuration
LEGAL_DB_PATH=data/legal_kb.db

# Application settings
STREAMLIT_PORT=8501
DEBUG_MODE=False

# Document processing limits
MAX_UPLOAD_SIZE=50MB
SUPPORTED_FORMATS=pdf,docx,txt
```

### Runtime Configuration
- Domain-specific rule weights
- Confidence thresholds
- Search result limits
- UI customization options

## Testing Strategy

### Unit Tests
- Knowledge base CRUD operations
- Inference engine rule matching
- Document processing accuracy
- Query processing validation

### Integration Tests
- End-to-end consultation workflow
- Document upload and analysis
- Knowledge base population
- Multi-user scenarios

### Performance Tests
- Response time benchmarks
- Memory usage profiling
- Concurrent user simulation
- Large document processing