# Automated Test-Case Generator for Telecom Equipment

A comprehensive system that generates 3GPP conformance test cases from equipment specifications using Retrieval-Augmented Generation (RAG) and Large Language Models (LLMs).

## 🎯 Overview

This system addresses the challenge of manually generating telecom equipment test cases by:

- **Ingesting 3GPP specifications** into a vector database for semantic search
- **Processing equipment specifications** (PDF, DOCX, Excel) to extract key parameters
- **Using AI agents** to retrieve relevant standards and generate structured test cases
- **Providing web search capabilities** for additional context when needed
- **Outputting downloadable test cases** in CSV/Excel formats

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Document      │    │   Vector Store  │    │   LLM Provider  │
│   Processing    │───▶│   (FAISS)       │───▶│   (OpenAI/Gemini)│
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Equipment     │    │   Agent         │    │   Test Case     │
│   Specifications│    │   Orchestration │    │   Generation    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- OpenAI API key or Google API key
- 8GB+ RAM (for vector operations)

### Installation

1. **Clone the repository:**
```bash
git clone <repository-url>
cd Agentic_Tester
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Set up environment variables:**
```bash
cp env.example .env
# Edit .env with your API keys
```

4. **Ingest 3GPP documents:**
```bash
python scripts/ingest_3gpp_docs.py --release 17 --max-docs 5
```

5. **Start the application:**
```bash
python -m src.main
```

6. **Access the web interface:**
Open http://localhost:8000 in your browser

## 📁 Project Structure

```
Agentic_Tester/
├── src/
│   ├── __init__.py
│   ├── config.py              # Configuration management
│   ├── models.py              # Data models and schemas
│   ├── main.py                # FastAPI application
│   ├── data_ingestion/
│   │   ├── __init__.py
│   │   ├── document_processor.py  # Document parsing utilities
│   │   └── gpp_downloader.py      # 3GPP document downloader
│   ├── vector_store/
│   │   ├── __init__.py
│   │   └── faiss_store.py         # FAISS vector database
│   └── agents/
│       ├── __init__.py
│       ├── llm_provider.py        # LLM abstraction layer
│       ├── web_search.py          # Web search agent
│       └── test_case_agent.py     # Main orchestration agent
├── scripts/
│   └── ingest_3gpp_docs.py        # Data ingestion script
├── static/
│   └── index.html                 # Web interface
├── data/                          # Data storage (created at runtime)
├── logs/                          # Application logs (created at runtime)
├── requirements.txt
├── env.example
└── README.md
```

## 🔧 Configuration

### Environment Variables

Create a `.env` file with the following variables:

```env
# LLM API Keys (at least one required)
OPENAI_API_KEY=your_openai_api_key_here
GOOGLE_API_KEY=your_google_api_key_here

# Vector Database
VECTOR_DB_PATH=./data/vector_db
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2

# Application
APP_HOST=0.0.0.0
APP_PORT=8000
DEBUG=True

# Database
DATABASE_URL=sqlite:///./data/test_cases.db

# Security
SECRET_KEY=your_secret_key_here
MAX_FILE_SIZE=50MB

# 3GPP Documents
GPP_DOCS_PATH=./data/3gpp_docs
```

### LLM Providers

The system supports multiple LLM providers with automatic fallback:

- **OpenAI GPT-4**: Primary choice for high-quality test case generation
- **Google Gemini**: Alternative provider with good performance
- **Local Models**: Can be extended to support local LLM inference

## 📊 Usage

### Web Interface

1. **Upload Specification**: Upload your equipment specification document (PDF, DOCX, Excel)
2. **Define Requirements**: Enter your test case requirements and select categories
3. **Generate**: Click generate to create test cases
4. **Download**: Download results in CSV or Excel format

### API Endpoints

#### Upload Specification
```bash
POST /upload-specification
Content-Type: multipart/form-data

# Upload equipment specification document
```

#### Generate Test Cases
```bash
POST /generate-test-cases
Content-Type: application/json

{
  "document_id": "uuid",
  "user_prompt": "Generate RF conformance tests for 5G NR base station",
  "categories": ["RF Conformance", "RRM Tests"],
  "max_test_cases": 25
}
```

#### Download Results
```bash
GET /test-cases/{request_id}/download?format=csv
GET /test-cases/{request_id}/download?format=excel
```

### Command Line

#### Data Ingestion
```bash
# Download and process 3GPP documents
python scripts/ingest_3gpp_docs.py --release 17 --max-docs 10

# Process existing documents only
python scripts/ingest_3gpp_docs.py --skip-download
```

## 🧪 Test Case Categories

The system generates test cases across these categories:

### RF Conformance
- Transmit Power
- Spectrum Emission
- Receiver Sensitivity
- Adjacent Channel

### RRM Tests
- Handover
- Power Control
- Admission Control
- Load Balancing

### Protocol Tests
- Attach/Detach
- Paging
- Authentication
- Mobility

### SIM/USIM Functionality
- Card Detection
- PIN Verification
- File Access
- Security Features

## 🔍 How It Works

### 1. Document Processing
- Extracts text from various document formats
- Cleans and chunks content for optimal processing
- Identifies key equipment parameters

### 2. Vector Search
- Generates embeddings for 3GPP specifications
- Performs semantic search to find relevant clauses
- Ranks results by relevance and similarity

### 3. Agent Orchestration
- Combines retrieved 3GPP context with user requirements
- Performs web search for additional context when needed
- Assembles comprehensive prompts for LLM generation

### 4. Test Case Generation
- Uses structured prompts to generate consistent test cases
- Validates output format and completeness
- Applies equipment-specific parameters

### 5. Output Processing
- Formats test cases into structured data
- Provides multiple download formats
- Collects user feedback for improvement

## 📈 Evaluation & Metrics

The system tracks several metrics:

- **Coverage**: Percentage of relevant requirements addressed
- **Correctness**: Alignment with 3GPP clauses
- **User Satisfaction**: Feedback ratings and comments
- **Generation Quality**: Completeness and accuracy of test cases

## 🔒 Security & Compliance

- **Data Privacy**: User specifications are processed in-memory only
- **Secure Storage**: Vector database stored locally
- **API Security**: Rate limiting and input validation
- **3GPP Compliance**: Follows AI/ML guidelines for telecom standards

## 🛠️ Development

### Adding New Document Types

1. Extend `DocumentProcessor` class
2. Add new extraction method
3. Update supported formats list

### Adding New LLM Providers

1. Implement `LLMProvider` interface
2. Add to `LLMFactory`
3. Update configuration options

### Extending Test Categories

1. Add new categories to `TestCategory` enum
2. Update prompt templates
3. Add category-specific search logic

## 📝 API Documentation

Once the application is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🐛 Troubleshooting

### Common Issues

1. **Vector store empty**: Run data ingestion script first
2. **API key errors**: Check environment variables
3. **Memory issues**: Reduce chunk size or use smaller embedding model
4. **Download failures**: Check file permissions and disk space

### Logs

Application logs are stored in `logs/` directory:
- `ingestion.log`: Data ingestion process
- `application.log`: Main application logs

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- 3GPP for telecommunications standards
- OpenAI and Google for LLM APIs
- FAISS for vector similarity search
- FastAPI for the web framework

## 📞 Support

For questions and support:
- Create an issue in the repository
- Check the troubleshooting section
- Review the API documentation

---

**Note**: This system is designed for telecom equipment testing and should be used in conjunction with domain expertise and manual validation of generated test cases.
