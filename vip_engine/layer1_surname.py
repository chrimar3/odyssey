"""
Layer 1: Greek surname suffix detection.
Per Constitution Article III: Pattern ordering is longest-first, -ou last.
"""

import re
from typing import Any, Dict, Optional, Tuple

from .data.surname_patterns import (
    CYPRIOT_EXCLUSIVE_STEMS,
    CYPRIOT_STRONG_STEMS,
    CYPRIOT_WEAK_STEMS,
    ENGLISH_FALSE_POSITIVES,
    SUFFIX_PATTERNS,
)


def get_minimum_stem_length(suffix: str) -> int:
    """
    Return minimum stem length for each suffix.
    v3.1: Increased for high-risk patterns.

    Args:
        suffix: The suffix being matched (e.g., '-ellis', '-ou')

    Returns:
        Minimum required stem length (2 or 3)
    """
    HIGH_RISK_SUFFIXES = {"-ellis", "-allis", "-eas", "-ou"}

    if suffix in HIGH_RISK_SUFFIXES:
        return 3  # Stricter validation
    else:
        return 2  # Standard validation


def is_likely_false_positive(stem: str, suffix: str) -> bool:
    """
    Check if stem+suffix matches known English name pattern.

    Args:
        stem: The stem portion of the name (e.g., 'el' from 'ellis')
        suffix: The detected suffix (e.g., '-ellis')

    Returns:
        True if this is likely an English name false positive
    """
    if suffix in ENGLISH_FALSE_POSITIVES:
        full_name = stem.lower() + suffix.replace("-", "")
        if full_name in ENGLISH_FALSE_POSITIVES[suffix]:
            return True
    return False


def boost_ou_confidence(
    stem: str, base_confidence: float = 0.50
) -> Tuple[float, Optional[bool], str]:
    """
    Boost confidence for -ou endings based on stem recognition.

    v3.1 Tiers:
    - Exclusive Cypriot stems → 0.90
    - Strong Cypriot stems   → 0.75
    - Weak Cypriot stems     → 0.60
    - Partial match (4+ chars) → 0.55
    - Unknown → keep base (0.50)

    Args:
        stem: The part before -ou (e.g., 'georgi' from 'georgiou')
        base_confidence: Starting confidence (0.50 for ambiguous -ou)

    Returns:
        tuple: (boosted_confidence, is_cypriot, tier)
        - is_cypriot: True (confirmed), False (not), None (ambiguous)
    """
    stem_lower = stem.lower()

    # Tier 1: Exclusive Cypriot stems (very high confidence)
    if stem_lower in CYPRIOT_EXCLUSIVE_STEMS:
        return (0.90, True, "exclusive")

    # Tier 2: Strong Cypriot stems (high confidence)
    if stem_lower in CYPRIOT_STRONG_STEMS:
        return (0.75, True, "strong")

    # Tier 3: Weak Cypriot stems (medium confidence)
    if stem_lower in CYPRIOT_WEAK_STEMS:
        return (0.60, None, "weak")  # None = ambiguous (could be feminine mainland)

    # Tier 4: Partial matches (stem might be truncated)
    all_cypriot_stems = (
        CYPRIOT_EXCLUSIVE_STEMS | CYPRIOT_STRONG_STEMS | CYPRIOT_WEAK_STEMS
    )
    for cypriot_stem in all_cypriot_stems:
        if len(stem_lower) >= 4 and cypriot_stem.startswith(stem_lower[:4]):
            return (0.55, None, "partial")  # Ambiguous

    # Tier 5: No match - keep base confidence
    return (base_confidence, False, "unknown")


def check_surname_suffix(token: str) -> Optional[Dict[str, Any]]:
    """
    Check if token ends with a Greek surname suffix.
    Returns match details with Cypriot detection.

    v3.1 changes:
    - Pattern ordering fixed (longest-first)
    - 3-tier Cypriot stem detection
    - False positive mitigation
    - Variable minimum stem length

    Args:
        token: The input token to check (post Stage 0 normalization)

    Returns:
        Dict with match details or None if no match
    """
    token_lower = token.lower()

    for pattern, suffix, region, confidence in SUFFIX_PATTERNS:
        match = re.search(pattern, token_lower, re.IGNORECASE)
        if match:
            stem = token_lower[: match.start()]

            # Get minimum stem length for this suffix
            min_stem = get_minimum_stem_length(suffix)
            if len(stem) < min_stem:
                continue

            # Check for false positives
            if is_likely_false_positive(stem, suffix):
                continue

            # Initialize Cypriot detection
            is_cypriot: Optional[bool] = False
            cypriot_confidence = 0.0
            cypriot_tier: Optional[str] = None

            # High confidence: double-lambda patterns
            if suffix in ["-oulla", "-oullis", "-oullis/-oulla"]:
                is_cypriot = True
                cypriot_confidence = 0.85
                cypriot_tier = "double_lambda"

            # Variable confidence: -ou with stem analysis
            elif suffix == "-ou":
                boosted, is_cyp, tier = boost_ou_confidence(stem)
                confidence = boosted
                is_cypriot = is_cyp
                cypriot_confidence = boosted if is_cyp else 0.0
                cypriot_tier = tier

            return {
                "token": token,
                "suffix": suffix,
                "stem": stem,
                "region": region,
                "confidence": confidence,
                "is_cypriot": is_cypriot,
                "cypriot_confidence": cypriot_confidence,
                "cypriot_tier": cypriot_tier,
                "family_id": stem.upper(),
                "layer": "surname_suffix",
            }

    return None
