const fs = require('fs');
const { parseDateFlexible } = require('../utils/date');

function parseCSV(text) {
  const lines = text.trim().split(/\r?\n/);
  const header = lines.shift().split(',');
  const rows = lines.map(l => l.split(',')).map(cols => Object.fromEntries(header.map((h,i)=>[h, cols[i] ?? ''])));
  return rows;
}

function parseSupplyChainCSV(path) {
  const raw = fs.readFileSync(path, 'utf8');
  const rows = parseCSV(raw);
  if (rows.length === 0) return null;

  const orderId = rows[0]['Order_ID'] || '';
  const clientName = rows[0]['Customer'] || 'Supply Chain Partners';
  const orderDate = parseDateFlexible(rows[0]['Order_Date']) || '';
  const deliveryDate = parseDateFlexible(rows[0]['Ship_Date']) || '';

  const items = rows.map(r => ({
    product_code: r['Item_SKU'] || '',
    description: r['Product_Name'] || '',
    quantity: Number(r['Qty_Ordered'] || 0),
    unit_price: Number(r['Unit_Cost'] || 0),
    total_price: Number(r['Qty_Ordered'] || 0) * Number(r['Unit_Cost'] || 0)
  }));

  const orderTotal = items.reduce((s,i)=>s + (Number.isFinite(i.total_price) ? i.total_price : 0), 0);
  const notes = rows.map(r => r['Notes']).filter(Boolean).join('; ');

  const checks = [orderId, clientName, orderDate, deliveryDate, items.length > 0, orderTotal > 0];
  const score = checks.filter(Boolean).length / checks.length;

  return {
    order_id: orderId,
    client_name: clientName,
    order_date: orderDate,
    delivery_date: deliveryDate,
    items,
    order_total: Number(orderTotal.toFixed(2)),
    currency: 'USD',
    special_instructions: notes,
    confidence_score: Number(score.toFixed(2))
  };
}

module.exports = { parseSupplyChainCSV };
