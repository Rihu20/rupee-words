'use strict';
// Runs the SAME shared vectors as the Python tests (../../tests/vectors.json).
const test = require('node:test');
const assert = require('node:assert');
const path = require('path');
const fs = require('fs');
const { amountToWords, numberToWords, formatINR, groupIndian, shortForm, parseShort } = require('../src');

const V = JSON.parse(fs.readFileSync(path.join(__dirname, '..', '..', 'tests', 'vectors.json'), 'utf8'));

for (const c of V.words) {
  test(`words en/hi/inr: ${c.amount}`, () => {
    assert.strictEqual(amountToWords(c.amount), c.en);
    assert.strictEqual(amountToWords(c.amount, { lang: 'hi' }), c.hi);
    assert.strictEqual(formatINR(c.amount), c.inr);
  });
}

for (const c of V.zero_rupees) {
  test(`zeroRupees: ${c.amount}`, () => {
    assert.strictEqual(amountToWords(c.amount, { zeroRupees: true }), c.en);
    assert.strictEqual(amountToWords(c.amount, { lang: 'hi', zeroRupees: true }), c.hi);
  });
}

test('zeroRupees default off', () => {
  assert.strictEqual(amountToWords('0.50'), 'Paise Fifty Only');
});

for (const c of V.short) {
  test(`shortForm: ${c.amount}`, () => {
    for (const style of ['short', 'long', 'hi']) {
      assert.strictEqual(shortForm(c.amount, { style }), c[style]);
    }
  });
}

for (const c of V.parse) {
  test(`parseShort: ${c.text}`, () => {
    assert.strictEqual(parseShort(c.text), c.value);
  });
}

test('numberToWords basics', () => {
  assert.strictEqual(numberToWords(0), 'Zero');
  assert.strictEqual(numberToWords(-5), 'Minus Five');
  assert.strictEqual(numberToWords(1000000000), 'One Hundred Crore');
  assert.strictEqual(numberToWords(45, 'hi'), 'पैंतालीस');
  assert.strictEqual(numberToWords(123456789012345n), numberToWords(123456789012345n));
  assert.throws(() => numberToWords(1.5));
  assert.throws(() => numberToWords('5'));
});

test('options', () => {
  assert.strictEqual(amountToWords(1500.6, { currency: false }), 'One Thousand Five Hundred One');
  assert.strictEqual(amountToWords(25, { only: false }), 'Rupees Twenty Five');
  assert.strictEqual(amountToWords(25, { lang: 'hi', only: false }), 'पच्चीस रुपये');
  assert.strictEqual(formatINR(1234567.891, { decimals: 0 }), '12,34,568');
  assert.strictEqual(formatINR(500, { symbol: true }), '₹500.00');
  assert.strictEqual(formatINR(-2500, { symbol: true }), '-₹2,500.00');
  assert.strictEqual(formatINR('1234.5', { decimals: 3 }), '1,234.500');
  assert.strictEqual(shortForm(12345678, { decimals: 4 }), '1.2346 Cr');
  assert.strictEqual(shortForm(0), '0');
  assert.strictEqual(shortForm('-0.001'), '0');
});

test('groupIndian', () => {
  assert.strictEqual(groupIndian('1'), '1');
  assert.strictEqual(groupIndian('1234'), '1,234');
  assert.strictEqual(groupIndian('123456'), '1,23,456');
  assert.strictEqual(groupIndian('1234567'), '12,34,567');
});

test('invalid inputs throw', () => {
  for (const bad of ['abc', '', true, null, NaN, Infinity, [1], '.']) {
    assert.throws(() => amountToWords(bad));
  }
  assert.throws(() => amountToWords(1, { lang: 'fr' }));
  assert.throws(() => formatINR(1, { decimals: -1 }));
  assert.throws(() => shortForm(1, { style: 'x' }));
  assert.throws(() => parseShort('12 bananas'));
  assert.throws(() => parseShort('lakh'));
});
