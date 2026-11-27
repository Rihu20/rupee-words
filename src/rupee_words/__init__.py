"""rupee-words: Indian-style amount in words, digit grouping and lakh/crore short forms."""

__version__ = "0.1.0"

from .core import (
    amount_to_words,
    format_inr,
    group_indian,
    number_to_words,
    parse_short,
    round_half_up,
    short_form,
    to_decimal,
)

__all__ = [
    "__version__",
    "amount_to_words",
    "format_inr",
    "group_indian",
    "number_to_words",
    "parse_short",
    "round_half_up",
    "short_form",
    "to_decimal",
]
