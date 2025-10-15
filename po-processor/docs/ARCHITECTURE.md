### AI-Powered Purchase Order Extraction and Standardization

This document proposes a pragmatic architecture to automate extraction, transformation, and harmonization of purchase orders from heterogeneous sources into a unified JSON schema.

### 1) Document Ingestion Pipeline
- **Channels**: SFTP drop, email ingestion, API uploads, manual portal.
- **Staging**: Store originals and metadata in object storage (e.g., S3/GCS/Azure Blob) with immutability and versioning.
- **Classification**: Lightweight classifier routes files by type (PDF, image, Word, Excel, CSV, text) and client based on filename patterns and quick content probes.
- **Queueing**: Event-driven triggers enqueue processing (e.g., SQS/PubSub) for scalable workers.

### 2) AI/ML Components
- **OCR**: Use high-quality OCR for scanned PDFs/images (AWS Textract, Azure Read, Google Document AI). For on-prem: Tesseract + PaddleOCR ensemble.
- **Document Understanding**: Leverage layout-aware models for key-value and table extraction:
  - Cloud: Textract Forms + Tables, Azure Form Recognizer/Document Intelligence, Google DocAI Procurement Doc Parsers.
  - Open-source: LayoutLMv3/Donut + trOCR + Detectron2 for layout zones when cloud isn’t permitted.
- **NLP Normalization**: Entity resolution for dates, currency, item descriptions; fuzzy mapping of custom field names to canonical schema using a combination of:
  - Rule-based mappers and dictionaries
  - Embedding similarity (e.g., MiniLM, bge-small) for unseen field names
  - Few-shot LLM prompts for low-confidence fallbacks with cost/latency guards
- **Confidence Modeling**: Calibrate confidence from OCR, layout extraction, and rule matches. Train a small gradient-boosted model to estimate field-level confidence and aggregate to record-level score.

### 3) Data Processing Workflow
- **Steps**: Ingest → Classify → Extract → Normalize → Validate → Human Review (if needed) → Export
- **Cleaning & Normalization**: Date parsing, currency/locale handling, units normalization, item total reconciliation, deduplication by order id + line hash.
- **Validation**: JSON Schema + business rules (totals, required fields, cross-field checks). Versioned schemas with backward compatibility.
- **Human-in-the-Loop**:
  - Confidence thresholds to route ambiguous fields to a review UI.
  - Side-by-side original preview and extracted fields with diffs; partial acceptance.
  - Feedback stored to improve mappings and models (active learning).

### 4) Output Standardization
- **Schema**: `src/schema.json` defines the canonical structure. Maintain with semantic versioning (e.g., v1.2.0) and change logs.
- **Serialization**: Export as line-delimited JSON for streaming systems and batch JSON for file-based integrations. Optionally produce CSV for items.

### 5) Error Handling & Observability
- **Retries & Dead-Letter**: Exponential backoff; DLQ for operator triage.
- **Telemetry**: Per-document spans, field-level confidence histograms, exception tagging (Sentry/OpenTelemetry).
- **Data Quality**: Daily dashboards: pass rates, avg confidence, top failure reasons, SLA percentiles.

### 6) Security & Compliance
- **PII/PHI**: Redaction components for contact details when stored in non-prod.
- **Access**: IAM roles, KMS-managed encryption at rest and TLS in transit.
- **Residency**: Pluggable storage backends to satisfy regional constraints; on-prem deployments with k8s and CSI drivers.

### 7) Implementation Strategy
- **Tech Stack (reference)**:
  - Runtime: Python (workers), Node/TypeScript (review UI), Postgres (metadata), Redis (queues) or cloud-native queues.
  - OCR/DU: Cloud providers or open-source stack.
  - Infra: Kubernetes for scaling; Terraform/IaC; Feature flags.
- **MVP (8–10 weeks)**:
  1. Ingest S3 + SQS; PDF/CSV/Excel; rule-based normalization; JSON export
  2. Add OCR for scanned PDFs; simple review UI; basic confidence routing
  3. Add vendor integrations (SFTP push/API) and alerting
- **Full Solution**:
  - Active learning loop, embedding-based field mapping, multi-tenant controls, RBAC, audit logs.

### 8) Scalability Considerations
- **Throughput**: Horizontal workers; autoscaling by queue depth. Batching for small docs.
- **Cost**: Choice of OCR tier by document class, caching results, negotiated cloud pricing.
- **Extensibility**: Plug-in parser registry; schema version gates.

### 9) Integration Points
- **Upstream**: Email/MFP scanners, partner portals.
- **Downstream**: ERP/MRP via API or SFTP JSON drops; webhooks.

### 10) Risks & Mitigations
- **Low-quality scans**: Use image cleanup (deskew, denoise) and human review.
- **Novel formats**: Embedding-based mapping and fallback manual template creation.
- **Vendor lock-in**: Abstract OCR/DU behind provider interface; test suites per provider.
- **Data privacy**: Regional processing and on-prem option.
