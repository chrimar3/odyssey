"""
Aggregator: Combines signals from all detection layers.
Implements multi-signal boosting and dual interpretation resolution.
"""

from typing import Any, Dict, List, Optional

from .config import (
    CONFIDENCE_CAP,
    GREEK_DETECTION_THRESHOLD,
    LAYER_WEIGHTS,
    MULTI_SIGNAL_BOOST,
    PRODUCTION_THRESHOLD,
)

# Known tokens with specific primary interpretations
DUAL_INTERPRETATION_TOKENS = {
    "androulla": {"primary": "first_name", "note": "Cypriot feminine name"},
    "loizou": {"primary": "surname_suffix", "note": "Almost always surname in Cyprus"},
    "georgiou": {"primary": "surname_suffix", "note": "Patronymic, not first name"},
}


def resolve_dual_interpretation(
    layer1_result: Optional[Dict[str, Any]],
    layer2_result: Optional[Dict[str, Any]],
    token: str,
) -> Optional[Dict[str, Any]]:
    """
    When a token matches both surname suffix AND first name,
    use the higher confidence interpretation.

    Args:
        layer1_result: Result from check_surname_suffix()
        layer2_result: Result from check_first_name()
        token: The original token

    Returns:
        The winning interpretation with alternative documented
    """
    if not layer1_result or not layer2_result:
        return layer1_result or layer2_result

    if layer2_result["confidence"] >= layer1_result["confidence"]:
        return {
            **layer2_result,
            "dual_interpretation": True,
            "primary_layer": "first_name",
            "alternative": {"layer": "surname_suffix", "details": layer1_result},
        }
    else:
        return {
            **layer1_result,
            "dual_interpretation": True,
            "primary_layer": "surname_suffix",
            "alternative": {"layer": "first_name", "details": layer2_result},
        }


def calculate_greek_confidence(results: Dict[str, Any]) -> Dict[str, Any]:
    """
    Aggregate confidence scores from all detection layers.

    Multi-signal boosting:
    - 1 signal: base confidence
    - 2 signals: max + 0.05
    - 3+ signals: max + 0.10, capped at 0.99

    Args:
        results: Dict with keys 'surname_suffix', 'first_name',
            'semantic_prefix', 'unicode'

    Returns:
        Dict with aggregated detection result
    """
    signals: List[Dict[str, Any]] = []

    # Collect signals from each layer
    if results.get("surname_suffix"):
        signals.append(
            {
                "layer": "surname_suffix",
                "confidence": results["surname_suffix"]["confidence"],
                "weight": LAYER_WEIGHTS.get("surname_suffix", 1.0),
                "details": results["surname_suffix"],
            }
        )

    if results.get("first_name"):
        signals.append(
            {
                "layer": "first_name",
                "confidence": results["first_name"]["confidence"],
                "weight": LAYER_WEIGHTS.get("first_name", 0.9),
                "details": results["first_name"],
            }
        )

    if results.get("semantic_prefix"):
        signals.append(
            {
                "layer": "semantic_prefix",
                "confidence": results["semantic_prefix"]["confidence"],
                "weight": LAYER_WEIGHTS.get("semantic_prefix", 0.7),
                "details": results["semantic_prefix"],
            }
        )

    # Handle unicode pre-filter (special case)
    unicode_result = results.get("unicode")
    if unicode_result and unicode_result.get("auto_pass"):
        # Auto-pass: return immediately with confidence 1.0
        return {
            "is_greek": True,
            "confidence": 1.00,
            "meets_production_threshold": True,
            "evidence": [
                {
                    "layer": "unicode_prefilter",
                    "confidence": 1.00,
                    "details": unicode_result,
                }
            ],
            "regional_origin": None,
            "is_cypriot": False,
        }

    # No signals found
    if not signals:
        # Check if we have a unicode boost
        confidence_boost = 0.0
        if unicode_result:
            confidence_boost = unicode_result.get("confidence_boost", 0.0)

        return {
            "is_greek": False,
            "confidence": confidence_boost,
            "meets_production_threshold": False,
            "evidence": [],
            "regional_origin": None,
            "is_cypriot": False,
        }

    # Calculate base confidence (highest signal)
    base_confidence = max(s["confidence"] for s in signals)

    # Apply multi-signal boost
    if len(signals) >= 2:
        boost = MULTI_SIGNAL_BOOST * (len(signals) - 1)
        final_confidence = min(base_confidence + boost, CONFIDENCE_CAP)
    else:
        final_confidence = base_confidence

    # Apply unicode boost if present (additive, still capped)
    if unicode_result and unicode_result.get("confidence_boost"):
        final_confidence = min(
            final_confidence + unicode_result["confidence_boost"], CONFIDENCE_CAP
        )

    # Determine Cypriot status
    is_cypriot = False
    for s in signals:
        if s["details"].get("is_cypriot"):
            is_cypriot = True
            break

    # Extract regional origin
    regional_origin = None
    for s in signals:
        if s["details"].get("region"):
            regional_origin = {"source": s["layer"], "region": s["details"]["region"]}
            break

    return {
        "is_greek": final_confidence >= GREEK_DETECTION_THRESHOLD,
        "confidence": round(final_confidence, 2),
        "meets_production_threshold": final_confidence >= PRODUCTION_THRESHOLD,
        "evidence": signals,
        "regional_origin": regional_origin,
        "is_cypriot": is_cypriot,
    }
