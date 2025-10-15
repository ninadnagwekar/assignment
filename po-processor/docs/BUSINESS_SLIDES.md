### Slide 1 — Problem & Opportunity
- **Manual processing**: 500–800 POs/month across 25+ clients → delays and errors
- **Heterogeneity**: PDFs, Excel, Word, CSV, scanned forms
- **Opportunity**: AI-powered pipeline to standardize into one JSON format

### Slide 2 — Solution Overview
- **Ingest → Classify → Extract (OCR/NLP) → Normalize → Validate → Review → Export**
- **Unified Schema** enables single vendor integration and consistent downstream processing
- **Confidence-driven routing** to human-in-the-loop for edge cases

### Slide 3 — Technology & Architecture
- **OCR/DU**: Textract / Azure Doc Intelligence / Google DocAI or open-source alternative
- **Workers**: Python microservices on k8s, event-driven via queue
- **Storage**: Object storage for originals; Postgres for metadata; Redis/Queue
- **Review UI**: Web app with side-by-side document + extracted fields

### Slide 4 — ROI & Business Impact
- **Time savings**: 70–85% reduction in manual effort
- **Quality**: Fewer errors via validation & review; auditability improved
- **Scale**: Handle growth to 2–3k POs/month without linear headcount
- **Payback**: 3–6 months depending on OCR provider costs and labor rates

### Slide 5 — Risks & Mitigations
- **Low-quality scans** → image cleanup + human review
- **New formats** → embedding-based mapping + quick template authoring
- **Privacy** → regional processing, encryption, RBAC, on-prem option
- **Vendor lock-in** → provider abstraction; regression test suites

### Slide 6 — Phased Delivery
- **MVP (8–10 weeks)**: PDF/CSV/Excel, JSON export, basic review
- **Phase 2**: OCR for scans, confidence routing, monitoring
- **Phase 3**: Active learning, ERP integrations, SLOs & dashboards

### Slide 7 — Success Metrics & Team
- **Metrics**: First-pass yield, avg confidence, SLA on turnaround, exception rate
- **Team**: Tech lead, ML engineer, backend engineer, frontend engineer, QA, DevOps, PM
