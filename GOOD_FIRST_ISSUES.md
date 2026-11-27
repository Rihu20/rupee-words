# Good First Issues

1. **Marathi / Gujarati output** — add a `"mr"` or `"gu"` block to
   `data/words.json` (and the JS copy), allow it in `_lang()`, add vectors.

2. **"and" before the last group option** — some banks write
   "One Hundred and Five". Add `use_and=True` option in both languages.

3. **International system** — `system="international"` giving
   "One Million Two Hundred Thousand" and `1,234,567.89` grouping.

4. **Small CLI** — `python -m rupee_words 120000.5 --lang hi` printing words,
   grouped amount and short form.

5. **Other currencies' sub-units** — let users pass custom labels
   (`main="Dollars", sub="Cents"`) while keeping Indian grouping.
