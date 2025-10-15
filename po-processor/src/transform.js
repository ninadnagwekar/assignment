const { parseDateFlexible } = require('./utils/date');
const { validateStandardOrder } = require('./validate');

function normalizeOrder(po) {
  const normalized = { ...po };
  normalized.order_date = parseDateFlexible(po.order_date) || '';
  normalized.delivery_date = parseDateFlexible(po.delivery_date) || '';

  normalized.items = (po.items || []).map(it => ({
    product_code: String(it.product_code || '').trim(),
    description: String(it.description || '').trim(),
    quantity: Number(it.quantity || 0),
    unit_price: Number(it.unit_price || 0),
    total_price: Number(it.total_price || 0)
  }));

  // Recompute total if mismatched
  const sum = normalized.items.reduce((s,i)=>s + (Number.isFinite(i.total_price) ? i.total_price : 0), 0);
  if (!Number.isFinite(normalized.order_total) || Math.abs(sum - normalized.order_total) > 0.01) {
    normalized.order_total = Number(sum.toFixed(2));
  }

  if (!normalized.currency) normalized.currency = 'USD';
  if (normalized.special_instructions == null) normalized.special_instructions = '';

  // Confidence bump if totals align and mandatory fields present
  const mandatory = [normalized.order_id, normalized.client_name, normalized.order_date, normalized.delivery_date];
  const hasMandatory = mandatory.every(v => typeof v === 'string' ? v.trim().length>0 : !!v);
  const totalsAligned = Math.abs(sum - normalized.order_total) <= 0.01;
  let conf = Number(normalized.confidence_score ?? 0);
  if (hasMandatory) conf = Math.min(1, conf + 0.1);
  if (totalsAligned) conf = Math.min(1, conf + 0.05);
  normalized.confidence_score = Number(conf.toFixed(2));

  return normalized;
}

function validateOrder(po) {
  const res = validateStandardOrder(po);
  if (!res.valid) {
    return { ok: false, errors: res.errors };
  }
  return { ok: true, errors: [] };
}

module.exports = { normalizeOrder, validateOrder };
