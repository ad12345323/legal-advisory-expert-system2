# Legal Advisory Expert System

A comprehensive Legal Advisory Expert System built with Python and Streamlit that provides AI-powered legal guidance through rule-based reasoning, case analysis, and document processing.

## 🎯 Features

### Core Functionality
- **Legal Consultation**: Interactive Q&A system for legal queries
- **Document Analysis**: Upload and analyze legal documents (PDF, DOCX, TXT)
- **Knowledge Base Management**: Store and manage legal rules, cases, and precedents
- **Case Research**: Search and explore legal cases and precedents
- **System Analytics**: Track usage patterns and system performance

### Key Components
1. **Knowledge Base System** - Stores legal facts, rules, and case precedents
2. **Inference Engine** - Rule-based reasoning for legal advice generation
3. **Document Processor** - Legal document analysis and information extraction
4. **Streamlit Frontend** - Interactive web interface with multiple pages

## 🏗️ Project Structure

```
Legal Advisory Expert System/
├── src/                          # Main application source code
│   ├── knowledge_base.py         # Knowledge base management
│   ├── inference_engine.py       # Rule-based inference system
│   ├── document_processor.py     # Document analysis and processing
│   └── main.py                   # Streamlit frontend application
├── data/                         # Data files and knowledge base
│   ├── sample_knowledge.json     # Sample legal data
│   ├── load_sample_data.py      # Data loader script
│   └── legal_kb.db              # SQLite knowledge base (generated)
├── tests/                        # Unit tests
├── docs/                         # Documentation files
├── requirements.txt              # Python dependencies
├── setup.py                      # Package setup configuration
└── README.md                     # This file
```

## 🚀 Getting Started

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Installation

1. **Clone or download the project:**
   ```bash
   cd "Legal Advisory Expert System"
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Load sample data (optional but recommended):**
   ```bash
   python data/load_sample_data.py
   ```

4. **Run the application:**
   ```bash
   streamlit run src/main.py
   ```

5. **Open your web browser:**
   - The application will automatically open at `http://localhost:8501`

## 📖 Usage Guide

### Legal Consultation
1. Navigate to the "Legal Consultation" page
2. Describe your legal situation in the text area
3. Select the appropriate legal domain
4. Add key facts about your case
5. Click "Get Legal Advice" to receive AI-powered guidance

### Document Analysis
1. Go to the "Document Analysis" page
2. Upload a legal document (PDF, DOCX, or TXT)
3. Review the extracted information:
   - Document summary and key entities
   - Identified legal issues
   - Recommended actions

### Knowledge Base Management
1. Access the "Knowledge Base" page
2. Add new legal rules, cases, or facts
3. Browse existing knowledge
4. View knowledge base statistics

### Case Research
1. Use the "Case Research" page
2. Search for relevant cases using keywords
3. Filter by legal domain
4. Review case details and precedents

## 🔧 Configuration

### Database Setup
The system uses SQLite for data storage. The database is automatically created when you first run the application. To reset the database:

```bash
rm data/legal_kb.db
python data/load_sample_data.py
```

### Custom Knowledge Base
To add your own legal knowledge:

1. **Modify `data/sample_knowledge.json`** with your legal rules, cases, and facts
2. **Run the loader script:**
   ```bash
   python data/load_sample_data.py
   ```

### Example Rule Format:
```json
{
  "rule_id": "custom_001",
  "name": "Your Rule Name",
  "domain": "contract",
  "conditions": [
    "Condition 1",
    "Condition 2"
  ],
  "conclusion": "Legal conclusion when conditions are met",
  "confidence": 0.8,
  "source": "Legal citation or source",
  "priority": 1
}
```

## 🧪 Testing

Run the test suite:
```bash
python -m pytest tests/
```

## 📊 Legal Domains Supported

The system supports analysis across multiple legal domains:

- **Contract Law** - Contract formation, breach, remedies
- **Tort Law** - Negligence, liability, damages
- **Criminal Law** - Criminal liability, defenses, procedures
- **Family Law** - Divorce, custody, support
- **Employment Law** - Workplace rights, discrimination, termination
- **Property Law** - Ownership, real estate, landlord-tenant
- **Civil Rights** - Constitutional protections, civil liberties

## ⚠️ Legal Disclaimer

**IMPORTANT**: This system provides general legal information for educational purposes only and does not constitute legal advice. 

- The advice generated is based on general legal principles and may not apply to your specific situation
- Laws vary by jurisdiction and change over time
- Always consult with a qualified attorney for specific legal guidance
- This system should not be used as a substitute for professional legal counsel
- The developers assume no liability for actions taken based on system recommendations

## 🛠️ Development

### Adding New Features

1. **Create new rule types** in `knowledge_base.py`
2. **Extend inference logic** in `inference_engine.py`
3. **Add document processing** capabilities in `document_processor.py`
4. **Update the frontend** in `main.py`

### Dependencies

Core dependencies include:
- **Streamlit** - Web framework for the frontend
- **SQLite** - Database for knowledge storage
- **NLTK** - Natural language processing
- **pandas** - Data manipulation
- **PyPDF2** - PDF document processing
- **python-docx** - Word document processing

### Code Quality

- Follow PEP 8 style guidelines
- Add docstrings to all functions and classes
- Include type hints where appropriate
- Write unit tests for new functionality

## 📈 System Performance

The system is designed to handle:
- **Knowledge Base**: Thousands of legal rules and cases
- **Concurrent Users**: Multiple simultaneous consultations
- **Document Processing**: Files up to 50MB
- **Response Time**: Typical queries processed in under 5 seconds

## 🔮 Future Enhancements

Planned improvements include:
- **NLP Enhancement** - Advanced natural language understanding
- **Machine Learning** - Predictive case outcomes
- **Multi-language Support** - International legal systems
- **API Integration** - Connect to legal databases
- **Mobile App** - React Native mobile interface
- **Advanced Analytics** - Detailed usage and performance metrics

## 🤝 Contributing

We welcome contributions! Please:

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For technical support or questions:
- Check the documentation in the `docs/` directory
- Review the sample data format in `data/sample_knowledge.json`
- Examine the test cases in `tests/` for usage examples

## 🎓 Educational Use

This system is ideal for:
- **Law Students** - Learning legal reasoning and case analysis
- **Legal Professionals** - Research and preliminary case assessment
- **Educators** - Teaching legal concepts and AI applications
- **Researchers** - Studying expert systems and legal AI

---

**Version**: 1.0.0  
**Last Updated**: December 2024  
**Python Version**: 3.8+  
**License**: MIT