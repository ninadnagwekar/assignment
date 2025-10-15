const fs = require('fs');
const { parseDateFlexible } = require('../utils/date');
const { parseCurrencyToNumber, detectCurrency } = require('../utils/currency');

function parseTechCorpFromText(path) {
  const raw = fs.readFileSync(path, 'utf8');
  const lines = raw.split(/\r?\n/).map(l => l.trim()).filter(Boolean);

  let orderId = null;
  let clientName = null;
  let orderDate = null;
  let deliveryDate = null;
  const items = [];
  let orderTotal = null;
  let notes = '';
  let currency = 'USD';

  for (const line of lines) {
    if (!orderId) {
      const m = line.match(/PURCHASE\s+ORDER\s+#?([A-Za-z0-9\-]+)/i);
      if (m) orderId = m[1];
    }
    if (!clientName) {
      const m = line.match(/TechCorp\s+Solutions/i);
      if (m) clientName = 'TechCorp Solutions';
    }
    if (!orderDate) {
      const m = line.match(/Date:\s*(.*)$/i);
      if (m) orderDate = parseDateFlexible(m[1]);
    }
    if (!deliveryDate) {
      const m = line.match(/Delivery\s+Required:\s*(.*)$/i);
      if (m) deliveryDate = parseDateFlexible(m[1]);
    }
    if (/\|/.test(line) && /TC-/.test(line)) {
      const parts = line.split('|').map(s => s.trim());
      if (parts.length >= 5) {
        const code = parts[0];
        const desc = parts[1];
        const qty = Number(parts[2]);
        const unitPrice = parseCurrencyToNumber(parts[3]);
        const totalPrice = parseCurrencyToNumber(parts[4]);
        currency = detectCurrency(parts[3]) || currency;
        if (code && desc && Number.isFinite(qty) && Number.isFinite(unitPrice) && Number.isFinite(totalPrice)) {
          items.push({ product_code: code, description: desc, quantity: qty, unit_price: unitPrice, total_price: totalPrice });
        }
      }
    }
    const mTot = line.match(/^TOTAL:\s*(.*)$/i);
    if (mTot) {
      orderTotal = parseCurrencyToNumber(mTot[1]);
      currency = detectCurrency(mTot[1]) || currency;
    }
    const mNotes = line.match(/^Special\s+Notes:\s*(.*)$/i);
    if (mNotes) notes = mNotes[1];
  }

  // Confidence heuristic: proportion of core fields present
  let score = 0;
  const checks = [orderId, clientName, orderDate, deliveryDate, items.length > 0, orderTotal != null];
  score = checks.filter(Boolean).length / checks.length;

  return {
    order_id: orderId || '',
    client_name: clientName || 'TechCorp Solutions',
    order_date: orderDate || '',
    delivery_date: deliveryDate || '',
    items,
    order_total: orderTotal != null ? orderTotal : items.reduce((s,i)=>s+i.total_price,0),
    currency,
    special_instructions: notes || '',
    confidence_score: Number(score.toFixed(2))
  };
}

module.exports = { parseTechCorpFromText };
