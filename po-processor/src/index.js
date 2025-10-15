#!/usr/bin/env node
const fs = require('fs');
const path = require('path');
const { parseTechCorpFromText } = require('./parsers/techcorp_pdf_text');
const { parseGlobalMfgFromWorkbook } = require('./parsers/global_mfg_excel_like');
const { parseSupplyChainCSV } = require('./parsers/supply_chain_csv');
const { normalizeOrder, validateOrder } = require('./transform');

function processAndWrite(po, outPath) {
  const normalized = normalizeOrder(po);
  const validation = validateOrder(normalized);
  const result = { order: normalized, validation };
  fs.writeFileSync(outPath, JSON.stringify(result, null, 2));
  return result;
}

function main() {
  const root = path.resolve(__dirname, '..');
  const samples = path.join(root, 'samples');
  const outputs = path.join(root, 'outputs');
  if (!fs.existsSync(outputs)) fs.mkdirSync(outputs);

  const jobs = [
    {
      name: 'TechCorp Solutions (PDF-like text)',
      parser: () => parseTechCorpFromText(path.join(samples, 'techcorp_invoice.txt')),
      out: path.join(outputs, 'techcorp.json')
    },
    {
      name: 'Global Manufacturing Inc (Excel-like JSON)',
      parser: () => parseGlobalMfgFromWorkbook(path.join(samples, 'global_mfg_workbook.json')),
      out: path.join(outputs, 'global_mfg.json')
    },
    {
      name: 'Supply Chain Partners (CSV)',
      parser: () => parseSupplyChainCSV(path.join(samples, 'supply_chain_orders.csv')),
      out: path.join(outputs, 'supply_chain.json')
    }
  ];

  const summary = [];
  for (const job of jobs) {
    try {
      const po = job.parser();
      const { order, validation } = processAndWrite(po, job.out);
      summary.push({ name: job.name, output: job.out, ok: validation.ok, errors: validation.errors });
      console.log(`[OK] ${job.name} => ${job.out}`);
    } catch (err) {
      summary.push({ name: job.name, output: job.out, ok: false, errors: [String(err.message || err)] });
      console.error(`[FAIL] ${job.name}:`, err.message || err);
    }
  }

  fs.writeFileSync(path.join(outputs, 'summary.json'), JSON.stringify(summary, null, 2));
}

if (require.main === module) {
  main();
}

module.exports = { main };
