# Changelog

All notable changes to this project are documented here. Format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versions follow
[SemVer](https://semver.org/).

## [Unreleased]

### Added
- `zero_rupees` option (Python) / `zeroRupees` (JS): paise-only amounts print
  "Rupees Zero and Paise Fifty Only". Default off.

### Changed
- npm package renamed to `rupee-words-india` (`rupee-words` is taken on npm).
- JS test script is now `node --test`; CI runs the JS tests on Node 20 and 22;
  `engines.node` is `>=20`.
- Wording decisions recorded as final: "Rupees One Only", current Hindi spellings,
  half-up rounding.

## [0.1.0] - 2026-11-27

### Added
- `amount_to_words` (English cheque style + Hindi), `number_to_words`.
- `format_inr` with Indian digit grouping and optional ₹ symbol.
- `short_form` (Cr / L / K, long and Hindi labels) and `parse_short`.
- Exact half-up rounding via `Decimal` (Python) and `BigInt` (JS).
- JavaScript package in `js/` sharing the same test vectors.
