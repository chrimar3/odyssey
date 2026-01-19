"""
VIP Engine data models.
Per Constitution Article III: These definitions are authoritative.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional


class Layer(Enum):
    """Detection layer identifiers."""

    UNICODE_PREFILTER = "unicode_prefilter"
    SURNAME_SUFFIX = "surname_suffix"
    FIRST_NAME = "first_name"
    SEMANTIC_PREFIX = "semantic_prefix"


@dataclass
class Evidence:
    """Single detection signal from one layer."""

    layer: Layer
    match: str  # What was matched (e.g., "-opoulos", "Γιώργος")
    confidence: float  # Layer-specific confidence
    details: Dict[str, Any] = field(default_factory=dict)  # Layer-specific metadata


@dataclass
class DetectionResult:
    """Complete detection output for one username."""

    username: str
    is_greek: bool  # confidence >= GREEK_DETECTION_THRESHOLD
    confidence: float  # 0.00 - 0.99
    meets_production_threshold: bool  # confidence >= PRODUCTION_THRESHOLD
    is_cypriot: bool  # MVP: False (deferred)
    regional_origin: Optional[Dict[str, str]]  # MVP: None (deferred)
    evidence: List[Evidence] = field(default_factory=list)

    def evidence_summary(self) -> str:
        """Human-readable evidence string for CSV output."""
        parts = [
            f"{e.layer.value}:{e.match}({e.confidence:.2f})" for e in self.evidence
        ]
        return "; ".join(parts)
