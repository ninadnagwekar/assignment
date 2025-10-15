# AI-Powered Purchase Order Processing System

## Overview

This project demonstrates an AI-powered solution for automating the extraction, transformation, and standardization of purchase order data from diverse document formats (PDF, Excel, Word, CSV, scanned forms) into a unified JSON schema.

## Project Structure

```
.
├── README.md                          # This file
├── requirements.txt                   # Python dependencies
├── docs/                              # Technical documentation
│   ├── technical-architecture.md      # System architecture (40%)
│   ├── implementation-strategy.md     # Implementation roadmap (25%)
│   └── business-case.md              # ROI & risk assessment (15%)
├── presentation/                      # Business presentation
│   └── business-presentation.md       # Executive summary slides
├── src/                               # Proof of Concept Code (20%)
│   ├── parsers/                       # Document format parsers
│   │   ├── base_parser.py            # Base parser interface
│   │   ├── pdf_parser.py             # PDF document parser
│   │   ├── excel_parser.py           # Excel workbook parser
│   │   ├── word_parser.py            # Word document parser
│   │   └── csv_parser.py             # CSV file parser
│   ├── transformers/                  # Data transformation
│   │   └── data_transformer.py       # Standardization engine
│   ├── validators/                    # Schema validation
│   │   └── schema_validator.py       # JSON schema validator
│   ├── config.py                      # Configuration settings
│   └── main.py                        # Main processing pipeline
├── sample_data/                       # Test data files
│   ├── client_a_techcorp.txt         # PDF-like invoice data
│   ├── client_b_global_mfg.json      # Excel-like structured data
│   ├── client_c_regional.txt         # Word-like document
│   └── client_d_supply_chain.csv     # CSV data
├── output/                            # Generated JSON outputs
└── tests/                             # Unit tests
    └── test_parsers.py
```

## Quick Start

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd <repository-name>

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Running the POC

**Quick Demo (No Dependencies Required):**
```bash
# Run the simple demonstration script
python3 demo_simple.py

# This will:
# - Process 3 sample documents (PDF, Excel, CSV formats)
# - Generate standardized JSON output
# - Display results and confidence scores
```

**Full System (Requires Dependencies):**
```bash
# Install dependencies first
pip install -r requirements.txt

# Process all sample documents
python src/main.py

# Process a specific document
python src/main.py --input sample_data/client_a_techcorp.txt --format pdf

# Run with verbose output
python src/main.py --verbose
```

### Running Tests

```bash
# Install dependencies first
pip install -r requirements.txt

# Run all tests
pytest

# Run with coverage
pytest --cov=src tests/
```

### Expected Output

After running `python3 demo_simple.py`, you should see:
- Processing confirmation for 3 different document formats
- Confidence scores for each extraction (90%+ average)
- JSON files generated in the `output/` directory
- Sample output displayed showing the standardized schema

## Key Features

### 1. Multi-Format Document Processing
- **PDF Invoices**: Structured table extraction
- **Excel Workbooks**: Multi-sheet data consolidation
- **Word Documents**: Mixed format parsing
- **CSV Files**: Flexible column mapping
- **Scanned Forms**: OCR-ready architecture

### 2. Intelligent Data Extraction
- Pattern-based field identification
- Fuzzy matching for field names
- Date format normalization
- Currency and price parsing
- Confidence scoring

### 3. Standardized Output
- Unified JSON schema
- Automatic validation
- Data quality metrics
- Error reporting

### 4. Error Handling
- Graceful degradation
- Human-in-the-loop flagging
- Detailed logging
- Confidence thresholds

## Target Output Schema

```json
{
  "order_id": "string",
  "client_name": "string",
  "order_date": "YYYY-MM-DD",
  "delivery_date": "YYYY-MM-DD",
  "items": [
    {
      "product_code": "string",
      "description": "string",
      "quantity": number,
      "unit_price": number,
      "total_price": number
    }
  ],
  "order_total": number,
  "currency": "string",
  "special_instructions": "string",
  "confidence_score": number
}
```

## Documentation

### Technical Documentation
- **[Technical Architecture](docs/technical-architecture.md)**: Comprehensive system design including ingestion pipeline, AI/ML components, and data processing workflow
- **[Implementation Strategy](docs/implementation-strategy.md)**: Technology stack, MVP roadmap, and scalability considerations
- **[Business Case](docs/business-case.md)**: ROI analysis, risk assessment, and success metrics

### Business Presentation
- **[Executive Summary](presentation/business-presentation.md)**: 5-7 slide presentation covering the solution overview, business value, and implementation roadmap

## Technology Stack

### Current POC
- **Python 3.9+**: Core language
- **PyPDF2/pdfplumber**: PDF processing
- **python-docx**: Word document parsing
- **openpyxl/pandas**: Excel processing
- **jsonschema**: Schema validation

### Production Recommendations
- **Document AI**: Google Cloud Document AI, AWS Textract, Azure Form Recognizer
- **LLM Integration**: OpenAI GPT-4, Anthropic Claude, or local models (Llama 2)
- **OCR**: Tesseract, Google Cloud Vision API
- **Workflow**: Apache Airflow, Prefect
- **Storage**: AWS S3, Google Cloud Storage
- **Database**: PostgreSQL, MongoDB
- **Monitoring**: Prometheus, Grafana, DataDog

## Business Impact

### Current State
- **Volume**: 500-800 orders/month from 25+ clients
- **Manual Processing**: 15-20 minutes per order
- **Error Rate**: 5-8% requiring rework

### Expected Improvements
- **Processing Time**: 2-3 minutes per order (85% reduction)
- **Error Rate**: <1% with human review
- **Throughput**: Scale to 2000+ orders/month
- **ROI**: 6-9 month payback period

## Future Enhancements

1. **Advanced AI Integration**
   - Fine-tuned LLMs for domain-specific extraction
   - Active learning from human corrections
   - Multi-modal processing (text + images)

2. **Workflow Automation**
   - Real-time processing triggers
   - Automated vendor submission
   - Integration with ERP systems

3. **Analytics & Insights**
   - Order trend analysis
   - Client pattern recognition
   - Anomaly detection

## Contributors

This is a proof of concept developed as part of a technical assignment demonstrating AI-powered document processing capabilities.

## License

[Specify License]
