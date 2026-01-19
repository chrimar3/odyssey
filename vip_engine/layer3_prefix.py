"""
Layer 3: Greek semantic prefix detection.
Prefixes: Papa- (priest), Hatzi- (pilgrim), Kara- (black/brave), Konto- (short)
"""

from typing import Any, Dict, Optional, Tuple, cast

from .data.prefix_patterns import SEMANTIC_PREFIXES


def check_prefix(token: str) -> Optional[Dict[str, Any]]:
    """
    Check if token starts with a Greek semantic prefix.

    Args:
        token: The input token to check

    Returns:
        Dict with match details or None if no match
    """
    token_lower = token.lower()

    for prefix_name, prefix_data in SEMANTIC_PREFIXES.items():
        variants = cast(Tuple[str, ...], prefix_data["variants"])

        for variant in variants:
            if token_lower.startswith(variant):
                # Extract the remainder after the prefix
                remainder = token_lower[len(variant) :]

                # Require at least 2 characters after prefix
                if len(remainder) < 2:
                    continue

                return {
                    "token": token,
                    "prefix": prefix_name,
                    "variant_matched": variant,
                    "meaning": prefix_data["meaning"],
                    "confidence": prefix_data["confidence"],
                    "remainder": remainder,
                    "layer": "semantic_prefix",
                }

    return None
