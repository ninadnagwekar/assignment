function pad2(n) { return String(n).padStart(2, '0'); }

const MONTHS = {
  january: 1, february: 2, march: 3, april: 4, may: 5, june: 6,
  july: 7, august: 8, september: 9, october: 10, november: 11, december: 12
};

function isValidYMD(y, m, d) {
  const dt = new Date(Number(y), Number(m) - 1, Number(d));
  return dt && dt.getFullYear() === Number(y) && (dt.getMonth() + 1) === Number(m) && dt.getDate() === Number(d);
}

function parseDateFlexible(input) {
  if (!input || typeof input !== 'string') return null;
  const s = input.trim();

  // 1) YYYY-MM-DD or YYYY/MM/DD
  let m = s.match(/^(\d{4})[-\/]?(\d{2})[-\/]?(\d{2})$/);
  if (m) {
    const [_, y, mo, d] = m;
    if (isValidYMD(y, mo, d)) return `${y}-${pad2(mo)}-${pad2(d)}`;
  }

  // 2) YYYY-MM-DD with separators
  m = s.match(/^(\d{4})[-\/](\d{2})[-\/](\d{2})$/);
  if (m) {
    const [_, y, mo, d] = m;
    if (isValidYMD(y, mo, d)) return `${y}-${pad2(mo)}-${pad2(d)}`;
  }

  // 3) M/D/YYYY or MM/DD/YYYY
  m = s.match(/^(\d{1,2})\/(\d{1,2})\/(\d{4})$/);
  if (m) {
    const [_, mo, d, y] = m;
    if (isValidYMD(y, mo, d)) return `${y}-${pad2(mo)}-${pad2(d)}`;
  }

  // 4) Month DD, YYYY
  m = s.match(/^([A-Za-z]+)\s+(\d{1,2}),\s*(\d{4})$/);
  if (m) {
    const [_, monName, d, y] = m;
    const mo = MONTHS[monName.toLowerCase()];
    if (mo && isValidYMD(y, mo, d)) return `${y}-${pad2(mo)}-${pad2(d)}`;
  }

  return null;
}

module.exports = { parseDateFlexible };
