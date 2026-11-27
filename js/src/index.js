'use strict';
/**
 * rupee-words (JavaScript): Indian-style amount in words, digit grouping and
 * lakh/crore short forms. Exact decimal maths with BigInt (no float rounding
 * surprises): 1.005 -> 1.01, half away from zero.
 */
const WORDS = require('./words.json');

const PREFIX_RE = /^\s*(₹|rs\.?|inr)\s*/i;
const NUM_RE = /^([+-])?(\d*)(?:\.(\d*))?(?:[eE]([+-]?\d+))?$/;
const pow10 = (n) => 10n ** BigInt(n);

/**
 * Parse an amount into an exact decimal { neg, digits: BigInt, scale }.
 * @param {number|string|bigint} amount
 */
function parseAmount(amount) {
  let text;
  if (typeof amount === 'boolean') throw new TypeError('Booleans are not amounts');
  if (typeof amount === 'number') {
    if (!Number.isFinite(amount)) throw new RangeError('Amount must be finite');
    text = String(amount);
  } else if (typeof amount === 'bigint') {
    text = amount.toString();
  } else if (typeof amount === 'string') {
    text = amount.trim().replace(PREFIX_RE, '').replace(/[,\s]/g, '');
  } else {
    throw new TypeError(`Unsupported amount type: ${amount === null ? 'null' : typeof amount}`);
  }
  const m = NUM_RE.exec(text);
  if (!m || (!m[2] && !m[3])) throw new RangeError(`Not a valid amount: ${JSON.stringify(amount)}`);
  const intPart = m[2] || '';
  const frac = m[3] || '';
  const exp = m[4] ? parseInt(m[4], 10) : 0;
  let digits = BigInt((intPart + frac) || '0');
  let scale = frac.length - exp;
  if (scale < 0) {
    digits *= pow10(-scale);
    scale = 0;
  }
  return { neg: m[1] === '-' && digits !== 0n, digits, scale };
}

/** Round half away from zero to `places` decimals. */
function roundDec(dec, places) {
  if (dec.scale <= places) {
    return { neg: dec.neg, digits: dec.digits * pow10(places - dec.scale), scale: places };
  }
  const div = pow10(dec.scale - places);
  let q = dec.digits / div;
  if ((dec.digits % div) * 2n >= div) q += 1n;
  return { neg: dec.neg && q !== 0n, digits: q, scale: places };
}

function decToString(dec, stripZeros) {
  let s = dec.digits.toString().padStart(dec.scale + 1, '0');
  let out = dec.scale ? `${s.slice(0, -dec.scale)}.${s.slice(-dec.scale)}` : s;
  if (stripZeros && out.includes('.')) out = out.replace(/0+$/, '').replace(/\.$/, '');
  return (dec.neg && dec.digits !== 0n ? '-' : '') + out;
}

function lang(code) {
  if (code !== 'en' && code !== 'hi') throw new RangeError("lang must be 'en' or 'hi'");
  return WORDS[code];
}

function below100(n, w, code) {
  if (code === 'hi') return [w.below_100[n]];
  if (n < 20) return [w.ones[n]];
  const out = [w.tens[Math.floor(n / 10)]];
  if (n % 10) out.push(w.ones[n % 10]);
  return out;
}

function intWords(n, w, code) {
  let out = [];
  const crore = n / 10000000n;
  let rest = n % 10000000n;
  if (crore) out = out.concat(intWords(crore, w, code), [w.crore]);
  const groups = [
    [100000n, w.lakh],
    [1000n, w.thousand],
    [100n, w.hundred],
  ];
  for (const [size, label] of groups) {
    const part = Number(rest / size);
    rest %= size;
    if (part) out = out.concat(below100(part, w, code), [label]);
  }
  if (rest) out = out.concat(below100(Number(rest), w, code));
  return out;
}

/**
 * Spell a whole number in the Indian system.
 * @param {number|bigint} n integer
 * @param {'en'|'hi'} [code='en']
 */
function numberToWords(n, code = 'en') {
  const w = lang(code);
  if (typeof n === 'number') {
    if (!Number.isSafeInteger(n)) throw new RangeError('numberToWords expects a safe integer');
    n = BigInt(n);
  } else if (typeof n !== 'bigint') {
    throw new TypeError('numberToWords expects an integer');
  }
  if (n === 0n) return code === 'en' ? w.ones[0] : w.below_100[0];
  const words = intWords(n < 0n ? -n : n, w, code);
  if (n < 0n) words.unshift(w.minus);
  return words.join(' ');
}

/**
 * Spell a rupee amount.
 * @param {number|string|bigint} amount
 * @param {{lang?: 'en'|'hi', currency?: boolean, only?: boolean, zeroRupees?: boolean}} [opts]
 *   zeroRupees: paise-only amounts print "Rupees Zero and Paise Fifty Only".
 */
function amountToWords(amount, opts = {}) {
  const code = opts.lang || 'en';
  const currency = opts.currency !== false;
  const only = opts.only !== false;
  const zeroRupees = opts.zeroRupees === true;
  const w = lang(code);
  const dec = parseAmount(amount);

  if (!currency) {
    const r = roundDec(dec, 0);
    return numberToWords(r.neg ? -r.digits : r.digits, code);
  }
  const q = roundDec(dec, 2);
  const rupees = q.digits / 100n;
  const paise = Number(q.digits % 100n);
  const negative = q.neg;
  const rupeeWords = numberToWords(rupees, code);
  const paiseWords = paise ? numberToWords(paise, code) : '';
  const rupeeLabel = rupees === 1n ? w.rupee_singular : w.rupee;
  const paisaLabel = paise === 1 ? w.paisa_singular : w.paisa;

  const showRupees = rupees !== 0n || !paise || zeroRupees;
  const parts = [];
  if (negative) parts.push(w.minus);
  if (w.position === 'prefix') {
    if (showRupees) parts.push(rupeeLabel, rupeeWords);
    if (paise) {
      if (showRupees) parts.push(w.and);
      parts.push(paisaLabel, paiseWords);
    }
  } else {
    if (showRupees) parts.push(rupeeWords, rupeeLabel);
    if (paise) {
      if (showRupees) parts.push(w.and);
      parts.push(paiseWords, paisaLabel);
    }
  }
  if (only) parts.push(w.only);
  return parts.join(' ');
}

/** "1234567" -> "12,34,567" */
function groupIndian(digits) {
  if (digits.length <= 3) return digits;
  let head = digits.slice(0, -3);
  const tail = digits.slice(-3);
  const groups = [];
  while (head.length > 2) {
    groups.unshift(head.slice(-2));
    head = head.slice(0, -2);
  }
  if (head) groups.unshift(head);
  return groups.concat([tail]).join(',');
}

/**
 * Format with Indian digit grouping: 1234567.891 -> "12,34,567.89".
 * @param {number|string|bigint} amount
 * @param {{decimals?: number, symbol?: boolean}} [opts]
 */
function formatINR(amount, opts = {}) {
  const decimals = opts.decimals === undefined ? 2 : opts.decimals;
  if (!Number.isInteger(decimals) || decimals < 0) throw new RangeError('decimals must be >= 0');
  const q = roundDec(parseAmount(amount), decimals);
  const text = decToString({ neg: false, digits: q.digits, scale: q.scale }, false);
  const [intPart, frac] = text.split('.');
  let out = groupIndian(intPart) + (decimals ? `.${frac}` : '');
  if (opts.symbol) out = `₹${out}`;
  return (q.neg ? '-' : '') + out;
}

/**
 * Compact form: 12500000 -> "1.25 Cr" (style 'short'), "1.25 Crore" ('long'), "1.25 करोड़" ('hi').
 * @param {number|string|bigint} amount
 * @param {{decimals?: number, style?: 'short'|'long'|'hi'}} [opts]
 */
function shortForm(amount, opts = {}) {
  const decimals = opts.decimals === undefined ? 2 : opts.decimals;
  const style = opts.style || 'short';
  if (!['short', 'long', 'hi'].includes(style)) throw new RangeError("style must be 'short', 'long' or 'hi'");
  const dec = parseAmount(amount);
  const sign = dec.neg ? '-' : '';
  const mag = { neg: false, digits: dec.digits, scale: dec.scale };
  // Units largest-first, plus a "plain" unit of 1.
  const units = WORDS.short_units.concat([{ value: 1 }]);
  const zerosOf = (u) => String(u.value).length - 1;
  const scaleBy = (u) => roundDec({ ...mag, scale: mag.scale + zerosOf(u) }, decimals);
  const intDigits = mag.digits / pow10(mag.scale);
  // 1) pick the biggest unit not larger than the amount
  let idx = units.findIndex((u) => intDigits >= BigInt(u.value));
  if (idx === -1) idx = units.length - 1; // amounts below 1 use the plain unit
  let scaled = scaleBy(units[idx]);
  // 2) if rounding reached the next unit (99.999 L -> 100 L), promote it (1 Cr)
  while (idx > 0) {
    const ratio = BigInt(units[idx - 1].value / units[idx].value);
    if (scaled.digits < ratio * pow10(decimals)) break;
    idx -= 1;
    scaled = scaleBy(units[idx]);
  }
  const unit = units[idx];
  const label = unit.value === 1 ? '' : ` ${unit[style]}`;
  return `${scaled.digits === 0n ? '' : sign}${decToString(scaled, true)}${label}`;
}

/**
 * Parse "1.25 Cr", "15 lakh", "2.5L", "45k" -> exact amount as a string ("12500000").
 * @param {string} text
 * @returns {string}
 */
function parseShort(text) {
  const m = /^\s*(-?[0-9.,]+)\s*([^\d\s.]*)\s*$/.exec(String(text));
  if (!m) throw new RangeError(`Cannot parse ${JSON.stringify(text)}`);
  const num = parseAmount(m[1]);
  const unitText = m[2].toLowerCase();
  if (!unitText) return decToString(num, true);
  const unit = WORDS.short_units.find((u) => u.aliases.includes(unitText) || u.hi === unitText);
  if (!unit) throw new RangeError(`Unknown unit ${JSON.stringify(m[2])}`);
  return decToString({ ...num, digits: num.digits * BigInt(unit.value) }, true);
}

module.exports = { amountToWords, numberToWords, formatINR, groupIndian, shortForm, parseShort };
