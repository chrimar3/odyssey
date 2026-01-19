"""
Greek semantic prefix patterns.
"""

from typing import Any, Dict

SEMANTIC_PREFIXES: Dict[str, Dict[str, Any]] = {
    "papa": {
        "variants": ("papa", "pappa"),
        "meaning": "priest descendant",
        "confidence": 0.85,
    },
    "hatzi": {
        "variants": ("hatzi", "hadji", "chatzi", "xatzi", "hatji"),
        "meaning": "pilgrim",
        "confidence": 0.90,
    },
    "kara": {
        "variants": ("kara", "cara"),
        "meaning": "Turkish black/brave",
        "confidence": 0.80,
    },
    "konto": {
        "variants": ("konto", "conto", "kondo", "condo"),
        "meaning": "short stature",
        "confidence": 0.80,
    },
}
