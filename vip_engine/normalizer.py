"""
VIP Engine normalization functions.
Per Constitution Article III: 10-step order-dependent pipeline.
"""

import re
from typing import List

INFORMAL_MAPPINGS = {"8": "th", "3": "x", "4": "ps"}


def normalize_username(username: str) -> List[str]:
    """
    Stage 0: Clean and tokenize username.
    NOTE: Does NOT degeminate - Layer 1 needs raw double consonants.

    Args:
        username: Raw Instagram username

    Returns:
        List of cleaned tokens (min 2 chars each)
    """
    result = username.lower()

    # Split on delimiters first
    tokens = re.split(r"[_\-\.~]+", result)

    # Clean and filter each token
    cleaned = []
    for token in tokens:
        # First, strip trailing pure numeric sequences (like 123, 2024)
        token = re.sub(r"[0-9]+$", "", token)

        # Apply informal mappings (Greek keyboard substitutions: 8=θ, 3=ξ, 4=ψ)
        # These apply when digit appears in phonetic context (start or between letters)
        for informal, standard in INFORMAL_MAPPINGS.items():
            token = token.replace(informal, standard)

        # Remove any remaining numbers
        token = re.sub(r"[0-9]+", "", token)

        # Remove non-alpha characters
        token = re.sub(r"[^a-zA-Z]", "", token)

        if len(token) >= 2:
            cleaned.append(token)

    return cleaned


def normalize_complete(token: str) -> str:
    """
    Complete 10-step phonetic normalization.
    ORDER IS CRITICAL - do not reorder steps.

    Args:
        token: Input token to normalize

    Returns:
        Phonetically normalized string
    """
    result = token.lower()

    # Step 1: Informal keyboard mappings
    result = result.replace("8", "th")
    result = result.replace("3", "x")
    result = result.replace("4", "ps")

    # Step 2: Classical spellings
    result = result.replace("ph", "f")
    result = result.replace("rh", "r")
    result = result.replace("ks", "x")  # v3.2 fix

    # Step 3: αυ/ευ normalization (to voiced form)
    result = result.replace("af", "av")
    result = result.replace("ef", "ev")
    result = result.replace("au", "av")
    result = result.replace("eu", "ev")

    # Step 4: Chi standardization
    result = result.replace("ch", "x")
    result = result.replace("kh", "x")

    # Step 5: Gamma palatalization (v3.2 fix: prevent double-yi)
    result = re.sub(r"gi([aeiou])", r"yi\1", result)
    result = re.sub(r"j([aeiou])", r"yi\1", result)
    result = re.sub(r"^y(?!i)([aeiou])", r"yi\1", result)  # word-initial only
    result = result.replace("gg", "ng")

    # Step 6: μπ/ντ/γκ normalization (initial position)
    for pattern, canonical in [
        ("mp", "b"),
        ("mb", "b"),
        ("nt", "d"),
        ("nd", "d"),
        ("gk", "g"),
        ("nk", "g"),
        ("ng", "g"),
    ]:
        if result.startswith(pattern):
            result = canonical + result[len(pattern) :]
            break

    # Step 7: Iotacism convergence
    result = result.replace("ei", "i")
    result = result.replace("oi", "i")
    result = result.replace("ee", "i")

    # Step 8: Omega normalization
    result = result.replace("w", "o")

    # Step 9: Degemination
    result = re.sub(r"([bcdfghjklmnpqrstvwxz])\1+", r"\1", result)

    return result
