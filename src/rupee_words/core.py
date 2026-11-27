"""Spell and format rupee amounts the Indian way.

All arithmetic uses :class:`decimal.Decimal`, so ``1.005`` rounds to ``1.01``
(half-up, like a cashier) instead of the float surprise ``1.00``.
"""

from __future__ import annotations

import json
import re
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from functools import lru_cache
from importlib import resources
from typing import Any, Dict, List, Union

Number = Union[int, float, str, Decimal]

LAKH = 100_000
CRORE = 10_000_000
_PAISE = Decimal("0.01")


@lru_cache(maxsize=None)
def _words() -> Dict[str, Any]:
    text = resources.files("rupee_words").joinpath("data").joinpath("words.json").read_text(encoding="utf-8")
    return json.loads(text)


def _lang(lang: str) -> Dict[str, Any]:
    data = _words()
    if lang not in ("en", "hi"):
        raise ValueError("lang must be 'en' or 'hi'")
    return data[lang]


def to_decimal(amount: Number) -> Decimal:
    """Convert ``amount`` to ``Decimal``.

    Accepts int, float, Decimal or strings such as ``"₹ 1,23,456.70"``,
    ``"Rs. 500"`` or ``"1e5"``.

    Raises:
        ValueError: for booleans, empty/invalid strings, NaN or infinity.
    """
    if isinstance(amount, bool):
        raise ValueError("Booleans are not amounts")
    if isinstance(amount, Decimal):
        value = amount
    elif isinstance(amount, int):
        value = Decimal(amount)
    elif isinstance(amount, float):
        value = Decimal(repr(amount))  # shortest repr, e.g. 1.005 -> "1.005"
    elif isinstance(amount, str):
        text = re.sub(r"(?i)^\s*(₹|rs\.?|inr)\s*", "", amount.strip())
        text = text.replace(",", "").replace(" ", "")
        try:
            value = Decimal(text)
        except InvalidOperation:
            raise ValueError(f"Not a valid amount: {amount!r}") from None
    else:
        raise ValueError(f"Unsupported amount type: {type(amount).__name__}")
    if not value.is_finite():
        raise ValueError("Amount must be finite")
    return value


def round_half_up(amount: Number, places: int = 2) -> Decimal:
    """Round half away from zero to ``places`` decimals (``2.345 -> 2.35``)."""
    return to_decimal(amount).quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)


def _split(amount: Number) -> "tuple[bool, int, int]":
    """Return ``(is_negative, rupees, paise)`` after rounding to paise."""
    q = round_half_up(amount, 2)
    negative = q < 0
    q = abs(q)
    rupees = int(q)
    paise = int((q - rupees) * 100)
    if rupees == 0 and paise == 0:
        negative = False  # never print "Minus Zero"
    return negative, rupees, paise


# --------------------------------------------------------------------- words
def _below_100(n: int, w: Dict[str, Any], lang: str) -> List[str]:
    if lang == "hi":
        return [w["below_100"][n]]
    if n < 20:
        return [w["ones"][n]]
    out = [w["tens"][n // 10]]
    if n % 10:
        out.append(w["ones"][n % 10])
    return out


def _int_words(n: int, w: Dict[str, Any], lang: str) -> List[str]:
    """Words for 1 <= n using crore / lakh / thousand / hundred groups."""
    out: List[str] = []
    crore, rest = divmod(n, CRORE)
    if crore:
        out += _int_words(crore, w, lang) + [w["crore"]]
    lakh, rest = divmod(rest, LAKH)
    if lakh:
        out += _below_100(lakh, w, lang) + [w["lakh"]]
    thousand, rest = divmod(rest, 1000)
    if thousand:
        out += _below_100(thousand, w, lang) + [w["thousand"]]
    hundred, rest = divmod(rest, 100)
    if hundred:
        out += _below_100(hundred, w, lang) + [w["hundred"]]
    if rest:
        out += _below_100(rest, w, lang)
    return out


def number_to_words(n: int, lang: str = "en") -> str:
    """Spell a whole number in the Indian system.

    >>> number_to_words(1234567)
    'Twelve Lakh Thirty Four Thousand Five Hundred Sixty Seven'
    >>> number_to_words(-5)
    'Minus Five'
    """
    w = _lang(lang)
    if isinstance(n, bool) or not isinstance(n, int):
        raise ValueError("number_to_words expects an int")
    if n == 0:
        return w["ones"][0] if lang == "en" else w["below_100"][0]
    words = _int_words(abs(n), w, lang)
    if n < 0:
        words.insert(0, w["minus"])
    return " ".join(words)


def amount_to_words(
    amount: Number,
    lang: str = "en",
    currency: bool = True,
    only: bool = True,
    zero_rupees: bool = False,
) -> str:
    """Spell a rupee amount, e.g. for cheques and invoices.

    Args:
        amount: Number or string (``"₹1,20,000.50"`` works).
        lang: ``"en"`` (default) or ``"hi"`` (Hindi).
        currency: If ``False``, return plain words for the amount rounded to the
            nearest rupee (no "Rupees"/"Paise"/"Only").
        only: Append "Only" / "मात्र" (cheque style).
        zero_rupees: For paise-only amounts, still print the rupee part:
            ``"Rupees Zero and Paise Fifty Only"`` instead of ``"Paise Fifty Only"``.

    Examples:
        >>> amount_to_words(120000.50)
        'Rupees One Lakh Twenty Thousand and Paise Fifty Only'
        >>> amount_to_words(120000.50, lang="hi")
        'एक लाख बीस हज़ार रुपये और पचास पैसे मात्र'
    """
    w = _lang(lang)
    if not currency:
        return number_to_words(int(round_half_up(amount, 0)), lang)

    negative, rupees, paise = _split(amount)
    rupee_words = number_to_words(rupees, lang)
    paise_words = number_to_words(paise, lang) if paise else ""
    rupee_label = w["rupee_singular"] if rupees == 1 else w["rupee"]
    paisa_label = w["paisa_singular"] if paise == 1 else w["paisa"]

    show_rupees = bool(rupees) or not paise or zero_rupees
    parts: List[str] = []
    if negative:
        parts.append(w["minus"])
    if w["position"] == "prefix":  # English: "Rupees X and Paise Y Only"
        if show_rupees:
            parts += [rupee_label, rupee_words]
        if paise:
            if show_rupees:
                parts.append(w["and"])
            parts += [paisa_label, paise_words]
    else:  # Hindi: "X रुपये और Y पैसे मात्र"
        if show_rupees:
            parts += [rupee_words, rupee_label]
        if paise:
            if show_rupees:
                parts.append(w["and"])
            parts += [paise_words, paisa_label]
    if only:
        parts.append(w["only"])
    return " ".join(parts)


# ----------------------------------------------------------------- formatting
def group_indian(digits: str) -> str:
    """Insert Indian commas into a string of digits: ``"1234567" -> "12,34,567"``."""
    if len(digits) <= 3:
        return digits
    head, tail = digits[:-3], digits[-3:]
    groups = []
    while len(head) > 2:
        groups.insert(0, head[-2:])
        head = head[:-2]
    if head:
        groups.insert(0, head)
    return ",".join(groups + [tail])


def format_inr(amount: Number, decimals: int = 2, symbol: bool = False) -> str:
    """Format with Indian digit grouping.

    >>> format_inr(1234567.891)
    '12,34,567.89'
    >>> format_inr(-2500, symbol=True)
    '-₹2,500.00'
    """
    if decimals < 0:
        raise ValueError("decimals must be >= 0")
    q = round_half_up(amount, decimals)
    negative = q < 0 and q != 0
    text = f"{abs(q):.{decimals}f}"
    int_part, _, frac = text.partition(".")
    out = group_indian(int_part) + (f".{frac}" if decimals else "")
    if symbol:
        out = "₹" + out
    return ("-" if negative else "") + out


def _strip_zeros(d: Decimal) -> str:
    text = f"{d:f}"
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return text


def short_form(amount: Number, decimals: int = 2, style: str = "short") -> str:
    """Compact amount in crore / lakh / thousand.

    Args:
        decimals: maximum decimals (trailing zeros are removed).
        style: ``"short"`` (``1.25 Cr``), ``"long"`` (``1.25 Crore``) or ``"hi"``
            (``1.25 करोड़``).

    >>> short_form(12500000)
    '1.25 Cr'
    >>> short_form(150000, style="long")
    '1.5 Lakh'
    """
    if style not in ("short", "long", "hi"):
        raise ValueError("style must be 'short', 'long' or 'hi'")
    value = to_decimal(amount)
    sign = "-" if value < 0 else ""
    mag = abs(value)
    units: List[Dict[str, Any]] = list(_words()["short_units"]) + [{"value": 1}]  # largest first
    step = Decimal(1).scaleb(-decimals)

    def scale_by(unit: Dict[str, Any]) -> Decimal:
        return (mag / Decimal(unit["value"])).quantize(step, rounding=ROUND_HALF_UP)

    # 1) the biggest unit not larger than the amount
    idx = next(i for i, u in enumerate(units) if mag >= u["value"] or u["value"] == 1)
    scaled = scale_by(units[idx])
    # 2) if rounding reached the next unit (99.999 L -> 100 L), promote it (1 Cr)
    while idx > 0 and scaled * units[idx]["value"] >= units[idx - 1]["value"]:
        idx -= 1
        scaled = scale_by(units[idx])
    if scaled == 0:
        sign = ""
    label = "" if units[idx]["value"] == 1 else f" {units[idx][style]}"
    return f"{sign}{_strip_zeros(scaled)}{label}"


def parse_short(text: str) -> Decimal:
    """Parse ``"1.25 Cr"``, ``"15 lakh"``, ``"2.5L"``, ``"45k"`` into a Decimal amount.

    Raises:
        ValueError: if the text cannot be parsed.
    """
    match = re.fullmatch(r"\s*(-?[0-9.,]+)\s*([^\d\s.]*)\s*", str(text))
    if not match:
        raise ValueError(f"Cannot parse {text!r}")
    number = to_decimal(match.group(1))
    unit_text = match.group(2).lower()
    if not unit_text:
        return number
    for unit in _words()["short_units"]:
        if unit_text in unit["aliases"] or unit_text == unit["hi"]:
            return number * unit["value"]
    raise ValueError(f"Unknown unit {match.group(2)!r} in {text!r}")
