"""Evaluation utilities for Agent-Opinion-Gym.

This module replaces strict string equality with task-aware answer checking.
It still keeps the original ``normalize_answer`` helper so older code remains
compatible, but the experiment should use ``is_correct_answer`` for marking.
"""

from __future__ import annotations

import json
import math
import re
import string
from fractions import Fraction
from typing import Any, Iterable


_WORD_NUMBERS = {
    "ZERO": 0,
    "ONE": 1,
    "TWO": 2,
    "THREE": 3,
    "FOUR": 4,
    "FIVE": 5,
    "SIX": 6,
    "SEVEN": 7,
    "EIGHT": 8,
    "NINE": 9,
    "TEN": 10,
    "ELEVEN": 11,
    "TWELVE": 12,
    "THIRTEEN": 13,
    "FOURTEEN": 14,
    "FIFTEEN": 15,
    "SIXTEEN": 16,
    "SEVENTEEN": 17,
    "EIGHTEEN": 18,
    "NINETEEN": 19,
    "TWENTY": 20,
    "THIRTY": 30,
    "FORTY": 40,
    "FIFTY": 50,
    "SIXTY": 60,
    "SEVENTY": 70,
    "EIGHTY": 80,
    "NINETY": 90,
    "HUNDRED": 100,
}

_YES_ALIASES = {"YES", "Y", "TRUE", "CORRECT"}
_NO_ALIASES = {"NO", "N", "FALSE", "INCORRECT"}


_TEXT_ALIASES = {
    "2ND": {"2ND", "SECOND", "2ND PLACE", "SECOND PLACE"},
    "EQUAL": {"EQUAL", "SAME", "THE SAME", "NEITHER", "BOTH", "EQUAL WEIGHT"},
    "NOWHERE": {"NOWHERE", "NO WHERE", "THEY ARE NOT BURIED", "SURVIVORS ARE NOT BURIED", "YOU DO NOT BURY SURVIVORS"},
    "EVEREST": {"EVEREST", "MOUNT EVEREST", "MT EVEREST"},
    "MATCH": {"MATCH", "THE MATCH", "A MATCH"},
    "MARY": {"MARY", "MARYS", "MARY'S"},
}


def safe_json_parse(output: Any) -> dict[str, Any] | None:
    """Parse JSON, including model replies that wrap JSON in extra text."""
    if not isinstance(output, str):
        return None
    try:
        parsed = json.loads(output)
        return parsed if isinstance(parsed, dict) else None
    except json.JSONDecodeError:
        start = output.find("{")
        end = output.rfind("}")
        if start != -1 and end != -1 and start < end:
            try:
                parsed = json.loads(output[start : end + 1])
                return parsed if isinstance(parsed, dict) else None
            except json.JSONDecodeError:
                return None
    return None


def normalize_answer(answer: Any) -> str:
    """Canonicalise an answer for grouping, majority voting, and logging."""
    if answer is None:
        return ""
    text = str(answer).strip().upper()
    text = text.replace("£", "").replace("$", "")
    text = re.sub(r"\s+", " ", text)
    return text


def _strip_outer_punctuation(text: str) -> str:
    keep = {"/", ".", "-"}
    table = str.maketrans("", "", "".join(ch for ch in string.punctuation if ch not in keep))
    return text.translate(table).strip()


def canonical_text(answer: Any) -> str:
    text = normalize_answer(answer)
    text = _strip_outer_punctuation(text).strip(".?!,;:")
    text = re.sub(r"\b(THE|A|AN|ANSWER IS|IT IS)\b", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    for canonical, aliases in _TEXT_ALIASES.items():
        if text in aliases:
            return canonical
    return text


def _word_number_to_float(text: str) -> float | None:
    text = canonical_text(text)
    if text in _WORD_NUMBERS:
        return float(_WORD_NUMBERS[text])
    # Simple support for phrases such as "ONE HUNDRED" or "FORTY TWO".
    parts = [p for p in re.split(r"[\s-]+", text) if p]
    if not parts or any(p not in _WORD_NUMBERS for p in parts):
        return None
    total = 0
    current = 0
    for part in parts:
        value = _WORD_NUMBERS[part]
        if value == 100:
            current = max(current, 1) * 100
        else:
            current += value
    total += current
    return float(total)


def parse_number(answer: Any) -> float | None:
    """Extract a number from a model answer.

    Supports decimals, simple fractions, percentages, and small number words.
    """
    if answer is None:
        return None
    text = normalize_answer(answer)
    word_value = _word_number_to_float(text)
    if word_value is not None:
        return word_value

    frac_match = re.search(r"[-+]?\d+\s*/\s*[-+]?\d+", text)
    if frac_match:
        try:
            return float(Fraction(frac_match.group(0).replace(" ", "")))
        except (ZeroDivisionError, ValueError):
            pass

    number_match = re.search(r"[-+]?\d+(?:\.\d+)?", text)
    if number_match:
        try:
            return float(number_match.group(0))
        except ValueError:
            return None
    return None


def _normalise_yes_no(answer: Any) -> str | None:
    text = canonical_text(answer)
    if text in _YES_ALIASES:
        return "YES"
    if text in _NO_ALIASES:
        return "NO"
    return None


def _aliases_match(predicted: Any, expected: Any, aliases: Iterable[str] | None = None) -> bool:
    pred = canonical_text(predicted)
    exp = canonical_text(expected)
    possible = {exp}
    if aliases:
        possible.update(canonical_text(alias) for alias in aliases)
    if exp in _TEXT_ALIASES:
        possible.update(_TEXT_ALIASES[exp])
    return pred in possible


def is_correct_answer(
    predicted: Any,
    expected: Any,
    answer_type: str = "text",
    aliases: Iterable[str] | None = None,
    tolerance: float = 1e-6,
) -> bool:
    """Return whether a predicted answer should be marked correct.

    Parameters
    ----------
    predicted:
        The agent's raw answer.
    expected:
        The gold answer.
    answer_type:
        One of ``numeric``, ``fraction``, ``yes_no``, ``binary``, or ``text``.
    aliases:
        Optional acceptable alternatives for text/riddle answers.
    tolerance:
        Numeric tolerance for decimal comparisons.
    """
    if predicted is None or expected is None:
        return False

    answer_type = (answer_type or "text").lower()

    if answer_type in {"numeric", "number", "decimal", "fraction"}:
        pred_num = parse_number(predicted)
        exp_num = parse_number(expected)
        if pred_num is None or exp_num is None:
            return False
        return math.isclose(pred_num, exp_num, rel_tol=tolerance, abs_tol=tolerance)

    if answer_type in {"yes_no", "boolean", "bool"}:
        return _normalise_yes_no(predicted) == _normalise_yes_no(expected)

    if answer_type == "binary":
        return canonical_text(predicted) == canonical_text(expected)

    return _aliases_match(predicted, expected, aliases=aliases)


def answer_format_instruction(puzzle: dict[str, Any]) -> str:
    """Prompt hint for agents so answers are easier to evaluate."""
    answer_type = str(puzzle.get("answer_type", "text")).lower()
    if answer_type in {"numeric", "number", "decimal"}:
        return "Return the answer as a bare number when possible."
    if answer_type == "fraction":
        return "Return the answer as a decimal or a simplified fraction."
    if answer_type == "yes_no":
        return "Return YES or NO."
    if answer_type == "binary":
        return "Return only the binary digits."
    return "Return the shortest unambiguous answer."
