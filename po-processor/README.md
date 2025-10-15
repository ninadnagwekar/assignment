### Purchase Order Data Extraction and Standardization (PoC)

This PoC demonstrates automated extraction, transformation, and harmonization of purchase order data from diverse formats into a unified JSON schema.

- **Parsers**: 
  - `TechCorp` PDF-like text (`samples/techcorp_invoice.txt`)
  - `Global Manufacturing` Excel-like JSON (`samples/global_mfg_workbook.json`)
  - `Supply Chain Partners` CSV (`samples/supply_chain_orders.csv`)
- **Pipeline**: Normalization, validation, confidence scoring, and output generation.

### Quickstart

- **Prereqs**: Node.js 18+
- **Install**: none (no external deps)
- **Run**:
```bash
node src/index.js
```
- **Outputs**: JSON files in `outputs/`, plus `outputs/summary.json`.

### Project Layout
- `src/` — code for parsers, normalization, and CLI
  - `src/parsers/techcorp_pdf_text.js`
  - `src/parsers/global_mfg_excel_like.js`
  - `src/parsers/supply_chain_csv.js`
  - `src/utils/date.js`, `src/utils/currency.js`
  - `src/transform.js`, `src/validate.js`, `src/index.js`
- `samples/` — mock inputs
- `outputs/` — generated results
- `docs/` — `ARCHITECTURE.md` and `BUSINESS_SLIDES.md`

### Target Output Schema
See `src/schema.json`.

### Assumptions
- USD default currency when unspecified.
- Mock inputs emulate realistic structures described in the assignment.

### Notes
- This PoC uses mock inputs to simulate different document types.
- Confidence scoring is heuristic for demonstration purposes.
