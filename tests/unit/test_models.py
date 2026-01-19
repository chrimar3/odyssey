"""
Unit tests for vip_engine.models module.
5 tests as per specification.
"""

from vip_engine.models import DetectionResult, Evidence, Layer


class TestLayerEnum:
    """Tests for Layer enum."""

    def test_layer_has_all_required_values(self):
        """Verify Layer enum has all required layer identifiers."""
        assert Layer.UNICODE_PREFILTER.value == "unicode_prefilter"
        assert Layer.SURNAME_SUFFIX.value == "surname_suffix"
        assert Layer.FIRST_NAME.value == "first_name"
        assert Layer.SEMANTIC_PREFIX.value == "semantic_prefix"


class TestEvidence:
    """Tests for Evidence dataclass."""

    def test_evidence_creation_with_required_fields(self):
        """Evidence can be created with required fields."""
        evidence = Evidence(
            layer=Layer.SURNAME_SUFFIX, match="-opoulos", confidence=0.95
        )
        assert evidence.layer == Layer.SURNAME_SUFFIX
        assert evidence.match == "-opoulos"
        assert evidence.confidence == 0.95
        assert evidence.details == {}

    def test_evidence_creation_with_details(self):
        """Evidence can be created with optional details."""
        details = {"region": "Peloponnese", "stem": "papado"}
        evidence = Evidence(
            layer=Layer.SURNAME_SUFFIX,
            match="-opoulos",
            confidence=0.95,
            details=details,
        )
        assert evidence.details == details


class TestDetectionResult:
    """Tests for DetectionResult dataclass."""

    def test_detection_result_creation(self):
        """DetectionResult can be created with all fields."""
        result = DetectionResult(
            username="nikos_papadopoulos",
            is_greek=True,
            confidence=0.99,
            meets_production_threshold=True,
            is_cypriot=False,
            regional_origin={"source": "surname_suffix", "region": "Peloponnese"},
        )
        assert result.username == "nikos_papadopoulos"
        assert result.is_greek is True
        assert result.confidence == 0.99
        assert result.meets_production_threshold is True
        assert result.is_cypriot is False
        assert result.regional_origin == {
            "source": "surname_suffix",
            "region": "Peloponnese",
        }
        assert result.evidence == []

    def test_evidence_summary_formats_correctly(self):
        """evidence_summary() produces correct CSV-friendly output."""
        evidence = [
            Evidence(layer=Layer.SURNAME_SUFFIX, match="-opoulos", confidence=0.95),
            Evidence(layer=Layer.FIRST_NAME, match="Νίκος", confidence=0.85),
        ]
        result = DetectionResult(
            username="nikos_papadopoulos",
            is_greek=True,
            confidence=0.99,
            meets_production_threshold=True,
            is_cypriot=False,
            regional_origin=None,
            evidence=evidence,
        )
        summary = result.evidence_summary()
        assert summary == "surname_suffix:-opoulos(0.95); first_name:Νίκος(0.85)"
