"""
Layer 2: Greek first name detection.
Handles phonetic matching, collision detection, and regional diagnostics.
"""

from typing import Any, Dict, Optional

from .data.firstname_index import (
    CONVERGENT_DIMINUTIVES,
    DIASPORA_CONFIDENCE,
    DISTINCTIVE_GREEK_SPELLINGS,
    FIRST_NAME_INDEX,
    HIGH_COLLISION_NAMES,
    REGIONAL_DIAGNOSTIC_NAMES,
)
from .normalizer import normalize_complete


def get_first_name_confidence(name: str, has_greek_surname: bool) -> float:
    """
    Adjust confidence based on collision risk.

    Args:
        name: The matched name
        has_greek_surname: Whether a Greek surname was also detected

    Returns:
        Confidence score for this first name match
    """
    name_lower = name.lower()

    # Distinctive spellings get full confidence standalone
    if name_lower in DISTINCTIVE_GREEK_SPELLINGS:
        return 0.95

    # HIGH_COLLISION requires corroboration
    if name_lower in HIGH_COLLISION_NAMES:
        if has_greek_surname:
            return 0.80  # Corroborated
        else:
            return 0.55  # Standalone - low confidence

    # Default for recognized Greek name (in equivalence class but not in either set)
    return 0.85


def check_first_name(
    token: str, has_greek_surname: bool = False
) -> Optional[Dict[str, Any]]:
    """
    Check if token matches a Greek first name.

    Detection Flow:
    1. Apply phonetic normalization
    2. Direct lookup in FIRST_NAME_INDEX
    3. Check DISTINCTIVE_GREEK_SPELLINGS
    4. Check regional diagnostic names
    5. Check convergent diminutives
    6. Check HIGH_COLLISION_NAMES with corroboration

    Args:
        token: The input token to check
        has_greek_surname: Whether a Greek surname was detected (for corroboration)

    Returns:
        Dict with match details or None if no match
    """
    # Step 1: Normalize token for matching
    normalized = normalize_complete(token)
    original_lower = token.lower()

    # Step 2: Direct lookup in FIRST_NAME_INDEX
    if normalized in FIRST_NAME_INDEX:
        canonical = FIRST_NAME_INDEX[normalized]
        confidence = get_first_name_confidence(original_lower, has_greek_surname)
        return {
            "token": token,
            "canonical": canonical,
            "normalized": normalized,
            "confidence": confidence,
            "match_type": "direct",
            "layer": "first_name",
        }

    # Also try original (some entries may be pre-normalized)
    if original_lower in FIRST_NAME_INDEX:
        canonical = FIRST_NAME_INDEX[original_lower]
        confidence = get_first_name_confidence(original_lower, has_greek_surname)
        return {
            "token": token,
            "canonical": canonical,
            "normalized": normalized,
            "confidence": confidence,
            "match_type": "direct",
            "layer": "first_name",
        }

    # Step 3: Check DISTINCTIVE_GREEK_SPELLINGS
    if original_lower in DISTINCTIVE_GREEK_SPELLINGS:
        # Find canonical from FIRST_NAME_INDEX
        canonical = FIRST_NAME_INDEX.get(original_lower, original_lower.title())
        return {
            "token": token,
            "canonical": canonical,
            "normalized": normalized,
            "confidence": 0.95,
            "match_type": "distinctive",
            "layer": "first_name",
        }

    # Step 4: Check regional diagnostic names
    if original_lower in REGIONAL_DIAGNOSTIC_NAMES:
        info = REGIONAL_DIAGNOSTIC_NAMES[original_lower]
        return {
            "token": token,
            "canonical": original_lower.title(),
            "normalized": normalized,
            "confidence": info["confidence"],
            "match_type": "regional_diagnostic",
            "region": info["region"],
            "exclusive": info["exclusive"],
            "layer": "first_name",
        }

    # Step 5: Check convergent diminutives
    if original_lower in CONVERGENT_DIMINUTIVES:
        candidates = CONVERGENT_DIMINUTIVES[original_lower]
        return {
            "token": token,
            "canonical": candidates,  # List of possible bases
            "normalized": normalized,
            "confidence": 0.50,  # Low confidence due to ambiguity
            "match_type": "convergent_diminutive",
            "ambiguous": True,
            "layer": "first_name",
        }

    # Step 6: Check HIGH_COLLISION_NAMES
    if original_lower in HIGH_COLLISION_NAMES:
        confidence = 0.80 if has_greek_surname else 0.55
        return {
            "token": token,
            "canonical": original_lower.title(),
            "normalized": normalized,
            "confidence": confidence,
            "match_type": "high_collision",
            "corroborated": has_greek_surname,
            "layer": "first_name",
        }

    # Step 7: Check diaspora confidence special cases
    if original_lower in DIASPORA_CONFIDENCE:
        confidence = DIASPORA_CONFIDENCE[original_lower]
        # Try to find canonical
        canonical = FIRST_NAME_INDEX.get(original_lower, original_lower.title())
        return {
            "token": token,
            "canonical": canonical,
            "normalized": normalized,
            "confidence": confidence,
            "match_type": "diaspora",
            "layer": "first_name",
        }

    # No match
    return None
