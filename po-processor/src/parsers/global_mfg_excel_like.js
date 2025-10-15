const fs = require('fs');
const { parseDateFlexible } = require('../utils/date');

function parseGlobalMfgFromWorkbook(path) {
  const raw = JSON.parse(fs.readFileSync(path, 'utf8'));
  const oi = raw['Order_Info'] || {};
  const li = raw['Line_Items'] || [];
  const notes = raw['Notes'] || {};

  const orderId = oi['Order#'] || '';
  const clientName = oi['Client_Name'] || 'Global Manufacturing Inc';
  const orderDate = parseDateFlexible(oi['Order_Created']) || '';
  const deliveryDate = parseDateFlexible(oi['Needed_By']) || '';

  const items = li.map(row => ({
    product_code: row['SKU'] || '',
    description: row['Item_Desc'] || '',
    quantity: Number(row['Order_Qty'] || 0),
    unit_price: Number(row['Price_Each'] || 0),
    total_price: Number(row['Order_Qty'] || 0) * Number(row['Price_Each'] || 0)
  }));

  const orderTotal = items.reduce((s,i)=>s + (Number.isFinite(i.total_price) ? i.total_price : 0), 0);
  const special = [notes['Special_Requirements'], notes['Delivery_Instructions']].filter(Boolean).join('; ');

  // Confidence heuristic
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
    special_instructions: special,
    confidence_score: Number(score.toFixed(2))
  };
}

module.exports = { parseGlobalMfgFromWorkbook };
