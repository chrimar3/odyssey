"""
Unicode pre-filter for Greek character detection.
Provides auto-pass for ≥3 consecutive Greek characters.
"""

from typing import Any, Dict, Tuple

from .config import (
    GREEK_UNICODE_RANGES,
    UNICODE_AUTO_PASS_CONSECUTIVE,
    UNICODE_HEAVY_BOOST,
    UNICODE_PARTIAL_BOOST,
)


def is_greek_char(char: str) -> bool:
    """Check if a character is in Greek Unicode range."""
    code_point = ord(char)
    for start, end in GREEK_UNICODE_RANGES:
        if start <= code_point <= end:
            return True
    return False


def count_greek_chars(text: str) -> Tuple[int, int, int]:
    """
    Count Greek characters and find max consecutive run.

    Returns:
        (total_greek, max_consecutive, total_chars)
    """
    total_greek = 0
    max_consecutive = 0
    current_consecutive = 0
    total_chars = 0

    for char in text:
        if char.isalpha():
            total_chars += 1
            if is_greek_char(char):
                total_greek += 1
                current_consecutive += 1
                max_consecutive = max(max_consecutive, current_consecutive)
            else:
                current_consecutive = 0

    return (total_greek, max_consecutive, total_chars)


def check_greek_unicode(text: str) -> Dict[str, Any]:
    """
    Check for Greek Unicode characters in text.

    Detection tiers:
    - ≥3 consecutive Greek chars → confidence 1.00 (auto-pass)
    - 1-2 Greek chars (isolated) → confidence boost +0.40
    - >30% Greek chars (scattered) → confidence boost +0.70
    - 0 Greek chars → confidence boost +0.00

    Args:
        text: The input text (username or full_name)

    Returns:
        Dict with detection results
    """
    total_greek, max_consecutive, total_chars = count_greek_chars(text)

    result: Dict[str, Any] = {
        "text": text,
        "total_greek_chars": total_greek,
        "max_consecutive": max_consecutive,
        "total_alpha_chars": total_chars,
        "layer": "unicode_prefilter",
    }

    # Tier 1: Auto-pass for ≥3 consecutive Greek characters
    if max_consecutive >= UNICODE_AUTO_PASS_CONSECUTIVE:
        result["auto_pass"] = True
        result["confidence"] = 1.00
        result["tier"] = "consecutive"
        return result

    # Calculate Greek ratio
    greek_ratio = total_greek / total_chars if total_chars > 0 else 0.0
    result["greek_ratio"] = greek_ratio

    # Tier 2: Heavy boost for >30% Greek characters
    if greek_ratio > 0.30:
        result["auto_pass"] = False
        result["confidence_boost"] = UNICODE_HEAVY_BOOST
        result["tier"] = "heavy"
        return result

    # Tier 3: Partial boost for 1-2 Greek characters
    if total_greek >= 1:
        result["auto_pass"] = False
        result["confidence_boost"] = UNICODE_PARTIAL_BOOST
        result["tier"] = "partial"
        return result

    # Tier 4: No Greek characters
    result["auto_pass"] = False
    result["confidence_boost"] = 0.0
    result["tier"] = "none"
    return result
