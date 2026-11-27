import json
from decimal import Decimal
from pathlib import Path

import pytest

from rupee_words import (
    amount_to_words,
    format_inr,
    group_indian,
    number_to_words,
    parse_short,
    round_half_up,
    short_form,
    to_decimal,
)

ROOT = Path(__file__).resolve().parents[1]
VECTORS = json.loads((Path(__file__).parent / "vectors.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("case", VECTORS["words"], ids=lambda c: str(c["amount"]))
def test_vectors_english(case):
    assert amount_to_words(case["amount"]) == case["en"]


@pytest.mark.parametrize("case", VECTORS["words"], ids=lambda c: str(c["amount"]))
def test_vectors_hindi(case):
    assert amount_to_words(case["amount"], lang="hi") == case["hi"]


@pytest.mark.parametrize("case", VECTORS["words"], ids=lambda c: str(c["amount"]))
def test_vectors_format_inr(case):
    assert format_inr(case["amount"]) == case["inr"]


@pytest.mark.parametrize("case", VECTORS["zero_rupees"], ids=lambda c: str(c["amount"]))
def test_vectors_zero_rupees(case):
    assert amount_to_words(case["amount"], zero_rupees=True) == case["en"]
    assert amount_to_words(case["amount"], lang="hi", zero_rupees=True) == case["hi"]


def test_zero_rupees_default_off():
    assert amount_to_words("0.50") == "Paise Fifty Only"
    assert amount_to_words("0.50", zero_rupees=False) == "Paise Fifty Only"


def test_npm_package_renamed_and_test_script():
    pkg = json.loads((ROOT / "js" / "package.json").read_text(encoding="utf-8"))
    assert pkg["name"] == "rupee-words-india"
    assert pkg["scripts"]["test"] == "node --test"
    assert "npm install rupee-words-india" in (ROOT / "README.md").read_text(encoding="utf-8")


@pytest.mark.parametrize("case", VECTORS["short"], ids=lambda c: str(c["amount"]))
@pytest.mark.parametrize("style", ["short", "long", "hi"])
def test_vectors_short(case, style):
    assert short_form(case["amount"], style=style) == case[style]


@pytest.mark.parametrize("case", VECTORS["parse"], ids=lambda c: c["text"])
def test_vectors_parse(case):
    assert parse_short(case["text"]) == Decimal(case["value"])


def test_js_words_json_is_identical():
    py = (ROOT / "src" / "rupee_words" / "data" / "words.json").read_text(encoding="utf-8")
    js = (ROOT / "js" / "src" / "words.json").read_text(encoding="utf-8")
    assert json.loads(py) == json.loads(js), "js/src/words.json must match the Python data file"


def test_number_to_words_basic():
    assert number_to_words(0) == "Zero"
    assert number_to_words(19) == "Nineteen"
    assert number_to_words(20) == "Twenty"
    assert number_to_words(-5) == "Minus Five"
    assert number_to_words(1000000000) == "One Hundred Crore"
    assert number_to_words(45, "hi") == "पैंतालीस"


def test_number_to_words_rejects_non_int():
    with pytest.raises(ValueError):
        number_to_words(1.5)  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        number_to_words(True)  # type: ignore[arg-type]


def test_hindi_all_100_words_present():
    from rupee_words.core import _words

    assert len(_words()["hi"]["below_100"]) == 100


def test_without_currency_and_only():
    assert amount_to_words(1500.6, currency=False) == "One Thousand Five Hundred One"
    assert amount_to_words(25, only=False) == "Rupees Twenty Five"
    assert amount_to_words(25, lang="hi", only=False) == "पच्चीस रुपये"


def test_invalid_inputs():
    for bad in ["abc", "", True, None, float("nan"), float("inf"), [1]]:
        with pytest.raises(ValueError):
            amount_to_words(bad)  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        amount_to_words(1, lang="fr")


def test_format_inr_options():
    assert format_inr(1234567.891, decimals=0) == "12,34,568"
    assert format_inr(500, symbol=True) == "₹500.00"
    assert format_inr(-2500, symbol=True) == "-₹2,500.00"
    assert format_inr(Decimal("1234.5"), decimals=3) == "1,234.500"
    with pytest.raises(ValueError):
        format_inr(1, decimals=-1)


@pytest.mark.parametrize(
    "digits,expected",
    [("1", "1"), ("123", "123"), ("1234", "1,234"), ("12345", "12,345"), ("123456", "1,23,456"), ("1234567", "12,34,567")],
)
def test_group_indian(digits, expected):
    assert group_indian(digits) == expected


def test_rounding_helpers():
    assert round_half_up(2.345) == Decimal("2.35")
    assert round_half_up("2.5", 0) == Decimal("3")
    assert round_half_up("-2.5", 0) == Decimal("-3")
    assert to_decimal("INR 1,000") == Decimal("1000")


def test_short_form_errors_and_decimals():
    assert short_form(12345678, decimals=4) == "1.2346 Cr"
    assert short_form(0) == "0"
    assert short_form("-0.001") == "0"
    with pytest.raises(ValueError):
        short_form(1, style="x")
    with pytest.raises(ValueError):
        parse_short("12 bananas")
    with pytest.raises(ValueError):
        parse_short("lakh")
