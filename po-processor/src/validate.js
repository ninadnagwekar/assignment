const { parseDateFlexible } = require('./utils/date');

function validateStandardOrder(order) {
  const errors = [];
  function ensure(condition, message) { if (!condition) errors.push(message); }

  ensure(order && typeof order === 'object', 'Order must be an object');
  if (!order || typeof order !== 'object') return { valid: false, errors };

  const requiredString = ['order_id','client_name','order_date','delivery_date','currency'];
  for (const key of requiredString) {
    ensure(typeof order[key] === 'string' && order[key].trim().length > 0, `${key} must be a non-empty string`);
  }

  // Dates
  ensure(!!parseDateFlexible(order.order_date), 'order_date must be YYYY-MM-DD or parseable');
  ensure(!!parseDateFlexible(order.delivery_date), 'delivery_date must be YYYY-MM-DD or parseable');

  // Items
  ensure(Array.isArray(order.items) && order.items.length > 0, 'items must be a non-empty array');
  if (Array.isArray(order.items)) {
    order.items.forEach((it, idx) => {
      ensure(typeof it.product_code === 'string', `items[${idx}].product_code must be string`);
      ensure(typeof it.description === 'string', `items[${idx}].description must be string`);
      ensure(typeof it.quantity === 'number' && Number.isFinite(it.quantity), `items[${idx}].quantity must be number`);
      ensure(typeof it.unit_price === 'number' && Number.isFinite(it.unit_price), `items[${idx}].unit_price must be number`);
      ensure(typeof it.total_price === 'number' && Number.isFinite(it.total_price), `items[${idx}].total_price must be number`);
    });
  }

  ensure(typeof order.order_total === 'number' && Number.isFinite(order.order_total), 'order_total must be number');
  if (order.confidence_score != null) {
    ensure(typeof order.confidence_score === 'number' && order.confidence_score >= 0 && order.confidence_score <= 1, 'confidence_score must be number [0,1]');
  }
  return { valid: errors.length === 0, errors };
}

module.exports = { validateStandardOrder };
