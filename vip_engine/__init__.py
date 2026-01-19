"""
VIP Engine — Greek Name Detection for Greeklish Usernames

Usage:
    from vip_engine import detect_greek

    result = detect_greek("nikos_papadopoulos")
    print(result.is_greek)       # True
    print(result.confidence)     # 0.99
    print(result.evidence)       # [Evidence(...), Evidence(...)]
"""

from typing import Any, Dict, Optional

from .aggregator import calculate_greek_confidence, resolve_dual_interpretation
from .config import GREEK_DETECTION_THRESHOLD, PRODUCTION_THRESHOLD
from .layer1_surname import check_surname_suffix
from .layer2_firstname import check_first_name
from .layer3_prefix import check_prefix
from .models import DetectionResult, Evidence, Layer
from .normalizer import normalize_username
from .unicode_prefilter import check_greek_unicode


def detect_greek(username: str) -> DetectionResult:
    """
    Detect if a username belongs to a Greek person.

    Pipeline:
    1. Stage 0: Normalize and tokenize username
    2. Unicode pre-filter: Check for Greek characters
    3. Layer 1: Check for surname suffixes
    4. Layer 2: Check for first name matches
    5. Layer 3: Check for semantic prefixes
    6. Aggregate: Combine signals and calculate final confidence

    Args:
        username: Instagram username (Latin script: a-z, 0-9, _, .)

    Returns:
        DetectionResult with confidence score and evidence
    """
    # Stage 0: Tokenize
    tokens = normalize_username(username)

    # Initialize results
    results: Dict[str, Optional[Dict[str, Any]]] = {
        "surname_suffix": None,
        "first_name": None,
        "semantic_prefix": None,
        "unicode": None,
    }

    # Check unicode (on original username)
    unicode_result = check_greek_unicode(username)
    results["unicode"] = unicode_result

    # Early exit for unicode auto-pass
    if unicode_result.get("auto_pass"):
        agg = calculate_greek_confidence(results)
        return DetectionResult(
            username=username,
            is_greek=agg["is_greek"],
            confidence=agg["confidence"],
            meets_production_threshold=agg["meets_production_threshold"],
            is_cypriot=agg["is_cypriot"],
            regional_origin=agg["regional_origin"],
            evidence=[
                Evidence(
                    layer=Layer.UNICODE_PREFILTER,
                    match="greek_unicode",
                    confidence=1.00,
                    details=unicode_result,
                )
            ],
        )

    # Process each token
    for token in tokens:
        # Layer 1: Surname suffix (on raw token - preserves double consonants)
        if not results["surname_suffix"]:
            l1_result = check_surname_suffix(token)
            if l1_result:
                results["surname_suffix"] = l1_result

        # Layer 3: Semantic prefix
        if not results["semantic_prefix"]:
            l3_result = check_prefix(token)
            if l3_result:
                results["semantic_prefix"] = l3_result

    # Determine if we have a surname for corroboration
    has_greek_surname = results["surname_suffix"] is not None

    # Layer 2: First name matching (with corroboration context)
    for token in tokens:
        if not results["first_name"]:
            l2_result = check_first_name(token, has_greek_surname)
            if l2_result:
                # Check for dual interpretation
                l1_for_token = (
                    check_surname_suffix(token)
                    if not results["surname_suffix"]
                    else None
                )
                if l1_for_token and l2_result:
                    resolved = resolve_dual_interpretation(
                        l1_for_token, l2_result, token
                    )
                    if resolved and resolved.get("primary_layer") == "first_name":
                        results["first_name"] = resolved
                    elif resolved:
                        results["surname_suffix"] = resolved
                else:
                    results["first_name"] = l2_result

    # Aggregate results
    agg = calculate_greek_confidence(results)

    # Build evidence list
    evidence = []
    for signal in agg.get("evidence", []):
        evidence.append(
            Evidence(
                layer=Layer(signal["layer"]),
                match=signal["details"].get("suffix")
                or signal["details"].get("canonical")
                or signal["details"].get("prefix", "match"),
                confidence=signal["confidence"],
                details=signal["details"],
            )
        )

    return DetectionResult(
        username=username,
        is_greek=agg["is_greek"],
        confidence=agg["confidence"],
        meets_production_threshold=agg["meets_production_threshold"],
        is_cypriot=agg["is_cypriot"],
        regional_origin=agg["regional_origin"],
        evidence=evidence,
    )


__all__ = [
    "detect_greek",
    "DetectionResult",
    "Evidence",
    "Layer",
    "PRODUCTION_THRESHOLD",
    "GREEK_DETECTION_THRESHOLD",
]
