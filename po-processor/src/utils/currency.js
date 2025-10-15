function parseCurrencyToNumber(input) {
  if (input == null) return null;
  if (typeof input === 'number') return input;
  const s = String(input).trim();
  if (!s) return null;
  const normalized = s.replace(/[$,]/g, '').replace(/\s+/g, '');
  const value = Number(normalized);
  return Number.isFinite(value) ? value : null;
}

function detectCurrency(input) {
  if (!input) return 'USD';
  const s = String(input);
  if (s.includes('$')) return 'USD';
  if (s.includes('€')) return 'EUR';
  if (s.includes('£')) return 'GBP';
  return 'USD';
}

module.exports = { parseCurrencyToNumber, detectCurrency };
