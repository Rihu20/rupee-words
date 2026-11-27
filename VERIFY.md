# Items to verify

This package has no tax rates, but wording conventions should be checked.

| # | Item | Where | Status |
|---|------|-------|--------|
| 1 | Hindi spellings of 1–99 (e.g. `छह`, `पाँच`, `उन्यासी`, `सड़सठ`) | `data/words.json` → `hi.below_100` | **Decided (27-Nov-2026): keep current spellings as final.** |
| 2 | Hindi singular `रुपया` / `पैसा` for exactly 1 | `core.py::amount_to_words` | **Decided: keep.** Part of the current Hindi wording. |
| 3 | English always "Rupees" / "Paise", e.g. "Rupees One Only" | `data/words.json` | **Decided: keep "Rupees One Only" as final.** |
| 4 | Paise-only format | `core.py` | **Resolved:** default stays "Paise Fifty Only"; `zero_rupees=True` (JS `zeroRupees: true`) prints "Rupees Zero and Paise Fifty Only". |
| 5 | Rounding: half away from zero to paise | `core.py::round_half_up` | **Decided: half-up is final.** |
| 6 | Short-form "K" for thousand | `data/words.json` → `short_units` | Open: informal; some prefer no thousand unit |
| 7 | npm package name `rupee-words-india` | `js/package.json` | Open: check it is still free on npm before the first publish |
