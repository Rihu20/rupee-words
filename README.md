# rupee-words

> Turn `120000.50` into **"Rupees One Lakh Twenty Thousand and Paise Fifty Only"** (or Hindi), format as `12,34,567.89`, and shorten to `1.25 Cr` — in Python **and** JavaScript.

[![CI](https://github.com/Rihu20/rupee-words/actions/workflows/ci.yml/badge.svg)](https://github.com/Rihu20/rupee-words/actions)
![Python](https://img.shields.io/badge/python-3.9%2B-blue) ![Node](https://img.shields.io/badge/node-20%2B-green) ![License: MIT](https://img.shields.io/badge/license-MIT-green)

- Indian numbering: thousand, lakh, crore (and "Twelve Thousand Crore" beyond)
- English (cheque style) and **Hindi** (`एक लाख बीस हज़ार रुपये और पचास पैसे मात्र`)
- Exact decimal rounding, half away from zero: `1.005 → 1.01` (no float bugs)
- Negative amounts, paise-only amounts, `"₹ 1,23,456.70"` / `"Rs. 500"` strings
- Indian digit grouping `12,34,567.89`, optional `₹`
- Short forms `1.25 Cr` / `1.25 Crore` / `1.25 करोड़`, and parsing `"2.5L"` back
- Zero dependencies. The Python and JS versions run the **same test vectors**.

## Install

```bash
pip install rupee-words            # Python
npm install rupee-words-india      # JavaScript (folder js/; the npm name "rupee-words" is taken)
```

## Usage (Python)

```python
from rupee_words import amount_to_words, format_inr, short_form, parse_short, number_to_words

# 1. Cheque / invoice wording
amount_to_words(120000.50)
# 'Rupees One Lakh Twenty Thousand and Paise Fifty Only'

# 2. Hindi
amount_to_words(120000.50, lang="hi")
# 'एक लाख बीस हज़ार रुपये और पचास पैसे मात्र'

# 3. Negative, paise-only and rounding
amount_to_words(-2500)      # 'Minus Rupees Two Thousand Five Hundred Only'
amount_to_words(0.75)       # 'Paise Seventy Five Only'
amount_to_words(0.50, zero_rupees=True)   # 'Rupees Zero and Paise Fifty Only'
amount_to_words(99.999)     # 'Rupees One Hundred Only'   (rounded to paise)

# 4. Indian digit grouping
format_inr(1234567.891)              # '12,34,567.89'
format_inr("-2500", symbol=True)     # '-₹2,500.00'
format_inr(1234567.5, decimals=0)    # '12,34,568'

# 5. Lakh / crore short forms
short_form(12500000)                 # '1.25 Cr'
short_form(150000, style="long")     # '1.5 Lakh'
short_form(9999999)                  # '1 Cr'  (rounding promotes the unit)
parse_short("2.5L")                  # Decimal('250000.0')

# 6. Plain number words
number_to_words(123456789012)
# 'Twelve Thousand Three Hundred Forty Five Crore Sixty Seven Lakh Eighty Nine Thousand Twelve'
amount_to_words(25, only=False)      # 'Rupees Twenty Five'
```

## Usage (JavaScript)

```js
const { amountToWords, formatINR, shortForm, parseShort } = require('rupee-words-india');

amountToWords(120000.5);                 // 'Rupees One Lakh Twenty Thousand and Paise Fifty Only'
amountToWords('1,20,000.50', { lang: 'hi' });
formatINR(1234567.891, { symbol: true }); // '₹12,34,567.89'
shortForm(12500000, { style: 'long' });   // '1.25 Crore'
parseShort('15 lakh');                    // '1500000'  (exact string)
amountToWords(0.5, { zeroRupees: true }); // 'Rupees Zero and Paise Fifty Only'
```

Pass amounts as **strings** (or BigInt) for values above `Number.MAX_SAFE_INTEGER`.

## Rounding rules

Amounts are rounded to 2 decimals (paise) using *half away from zero*
(`ROUND_HALF_UP` in Python's `decimal`): `1.005 → 1.01`, `-1.005 → -1.01`,
`-0.004 → 0` (never "Minus Zero"). Floats are converted through their shortest
representation (`repr` / `String()`), so both languages agree.

## Data

All words live in `src/rupee_words/data/words.json` (copied to
`js/src/words.json`; a test fails if they differ). See [VERIFY.md](VERIFY.md).

## हिंदी सारांश

`rupee-words` किसी भी रकम को भारतीय तरीके से शब्दों में लिखता है — जैसे चेक या बिल पर
"एक लाख बीस हज़ार रुपये और पचास पैसे मात्र"। यह 12,34,567.89 जैसे भारतीय कॉमा,
लाख/करोड़ के छोटे रूप (1.25 Cr) और पैसे की सही राउंडिंग भी संभालता है।
Python और JavaScript दोनों में उपलब्ध है।

## Contributing

New languages (Marathi, Gujarati, Tamil, Bengali …) are very welcome! See
[CONTRIBUTING.md](CONTRIBUTING.md) and [GOOD_FIRST_ISSUES.md](GOOD_FIRST_ISSUES.md).
Add your test cases to `tests/vectors.json` — both implementations will run them.
Run `pytest` and `cd js && npm test`.

## License

MIT © Himanshu Dhyani
