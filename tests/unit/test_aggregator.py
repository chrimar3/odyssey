"""
Unit tests for vip_engine/aggregator.py

Tests multi-signal boosting, unicode auto-pass, dual interpretation resolution,
confidence capping, and threshold logic.

Total tests: 25 (per CLAUDE_CODE_BOOTSTRAP_v2.md §15)
"""

from vip_engine.aggregator import (
    calculate_greek_confidence,
    resolve_dual_interpretation,
)
from vip_engine.config import (
    CONFIDENCE_CAP,
    GREEK_DETECTION_THRESHOLD,
    PRODUCTION_THRESHOLD,
)


class TestMultiSignalBoosting:
    """Test multi-signal boosting logic (1, 2, 3+ signals)."""

    def test_single_signal_no_boost(self):
        """Single signal: returns base confidence without boost."""
        results = {
            "surname_suffix": {
                "confidence": 0.85,
                "suffix": "-oulis",
                "stem": "georgi",
                "region": "Thessaly",
            },
            "first_name": None,
            "semantic_prefix": None,
            "unicode": None,
        }

        agg = calculate_greek_confidence(results)

        assert agg["confidence"] == 0.85
        assert len(agg["evidence"]) == 1
        assert agg["is_greek"] is True
        assert agg["meets_production_threshold"] is True

    def test_two_signals_boost_005(self):
        """Two signals: max + 0.05 boost."""
        results = {
            "surname_suffix": {
                "confidence": 0.85,
                "suffix": "-oulis",
                "stem": "georgi",
                "region": "Thessaly",
            },
            "first_name": {
                "confidence": 0.75,
                "canonical": "Γεώργιος",
                "match_type": "direct",
            },
            "semantic_prefix": None,
            "unicode": None,
        }

        agg = calculate_greek_confidence(results)

        # max(0.85, 0.75) + 0.05 = 0.90
        assert agg["confidence"] == 0.90
        assert len(agg["evidence"]) == 2
        assert agg["is_greek"] is True
        assert agg["meets_production_threshold"] is True

    def test_three_signals_boost_010(self):
        """Three signals: max + 0.10 boost."""
        results = {
            "surname_suffix": {
                "confidence": 0.88,
                "suffix": "-idis",
                "stem": "georgi",
                "region": "Pontus/N.Greece",
            },
            "first_name": {
                "confidence": 0.85,
                "canonical": "Γεώργιος",
                "match_type": "direct",
            },
            "semantic_prefix": {
                "confidence": 0.80,
                "prefix": "papa",
                "meaning": "priest descendant",
            },
            "unicode": None,
        }

        agg = calculate_greek_confidence(results)

        # max(0.88, 0.85, 0.80) + 0.10 = 0.98
        assert agg["confidence"] == 0.98
        assert len(agg["evidence"]) == 3
        assert agg["is_greek"] is True
        assert agg["meets_production_threshold"] is True

    def test_confidence_capped_at_099(self):
        """Multi-signal boost caps at 0.99, not exceeding."""
        results = {
            "surname_suffix": {
                "confidence": 0.95,
                "suffix": "-opoulos",
                "stem": "papad",
                "region": "Peloponnese",
            },
            "first_name": {
                "confidence": 0.95,
                "canonical": "Γεώργιος",
                "match_type": "distinctive",
            },
            "semantic_prefix": None,
            "unicode": None,
        }

        agg = calculate_greek_confidence(results)

        # max(0.95, 0.95) + 0.05 = 1.00 -> capped to 0.99
        assert agg["confidence"] == 0.99
        assert agg["confidence"] <= CONFIDENCE_CAP
        assert len(agg["evidence"]) == 2


class TestUnicodeAutoPass:
    """Test unicode auto-pass behavior."""

    def test_unicode_auto_pass_returns_100(self):
        """Unicode auto-pass: returns confidence 1.00 immediately."""
        results = {
            "surname_suffix": None,
            "first_name": None,
            "semantic_prefix": None,
            "unicode": {
                "auto_pass": True,
                "confidence": 1.00,
                "tier": "consecutive",
                "max_consecutive": 5,
            },
        }

        agg = calculate_greek_confidence(results)

        assert agg["confidence"] == 1.00
        assert agg["is_greek"] is True
        assert agg["meets_production_threshold"] is True
        assert len(agg["evidence"]) == 1
        assert agg["evidence"][0]["layer"] == "unicode_prefilter"
        assert agg["evidence"][0]["confidence"] == 1.00

    def test_unicode_auto_pass_ignores_other_signals(self):
        """Unicode auto-pass: ignores other layer results."""
        results = {
            "surname_suffix": {
                "confidence": 0.85,
                "suffix": "-oulis",
                "stem": "georgi",
                "region": "Thessaly",
            },
            "first_name": {
                "confidence": 0.95,
                "canonical": "Γεώργιος",
                "match_type": "direct",
            },
            "semantic_prefix": None,
            "unicode": {
                "auto_pass": True,
                "confidence": 1.00,
                "tier": "consecutive",
                "max_consecutive": 4,
            },
        }

        agg = calculate_greek_confidence(results)

        # Should return immediately with 1.00, ignoring other layers
        assert agg["confidence"] == 1.00
        assert len(agg["evidence"]) == 1
        assert agg["evidence"][0]["layer"] == "unicode_prefilter"


class TestNoSignalsCase:
    """Test behavior when no signals are detected."""

    def test_no_signals_no_unicode_returns_000(self):
        """No signals + no unicode: returns 0.0."""
        results = {
            "surname_suffix": None,
            "first_name": None,
            "semantic_prefix": None,
            "unicode": None,
        }

        agg = calculate_greek_confidence(results)

        assert agg["confidence"] == 0.0
        assert agg["is_greek"] is False
        assert agg["meets_production_threshold"] is False
        assert len(agg["evidence"]) == 0
        assert agg["regional_origin"] is None
        assert agg["is_cypriot"] is False

    def test_no_signals_with_unicode_boost_partial(self):
        """No signals but unicode partial boost: returns boost value."""
        results = {
            "surname_suffix": None,
            "first_name": None,
            "semantic_prefix": None,
            "unicode": {
                "auto_pass": False,
                "confidence_boost": 0.40,
                "tier": "partial",
            },
        }

        agg = calculate_greek_confidence(results)

        assert agg["confidence"] == 0.40
        assert agg["is_greek"] is False
        assert agg["meets_production_threshold"] is False
        assert len(agg["evidence"]) == 0

    def test_no_signals_with_unicode_boost_heavy(self):
        """
        No signals but unicode heavy boost: returns boost value but
        is_greek=False.
        """
        results = {
            "surname_suffix": None,
            "first_name": None,
            "semantic_prefix": None,
            "unicode": {
                "auto_pass": False,
                "confidence_boost": 0.70,
                "tier": "heavy",
            },
        }

        agg = calculate_greek_confidence(results)

        assert agg["confidence"] == 0.70
        # When no signals detected, is_greek is always False
        # even with high unicode boost
        assert agg["is_greek"] is False
        assert agg["meets_production_threshold"] is False
        assert len(agg["evidence"]) == 0


class TestCypriotStatusDetection:
    """Test Cypriot status detection from signals."""

    def test_cypriot_detected_from_surname_suffix(self):
        """Cypriot status detected from surname suffix layer."""
        results = {
            "surname_suffix": {
                "confidence": 0.85,
                "suffix": "-oullis",
                "stem": "georgi",
                "region": "Cyprus",
                "is_cypriot": True,
                "cypriot_confidence": 0.85,
            },
            "first_name": None,
            "semantic_prefix": None,
            "unicode": None,
        }

        agg = calculate_greek_confidence(results)

        assert agg["is_cypriot"] is True
        assert agg["regional_origin"]["region"] == "Cyprus"
        assert agg["regional_origin"]["source"] == "surname_suffix"

    def test_cypriot_not_detected_when_false(self):
        """Cypriot status False when no Cypriot markers."""
        results = {
            "surname_suffix": {
                "confidence": 0.95,
                "suffix": "-opoulos",
                "stem": "papad",
                "region": "Peloponnese",
                "is_cypriot": False,
            },
            "first_name": None,
            "semantic_prefix": None,
            "unicode": None,
        }

        agg = calculate_greek_confidence(results)

        assert agg["is_cypriot"] is False

    def test_cypriot_detected_first_signal_wins(self):
        """When multiple signals, first Cypriot=True wins."""
        results = {
            "surname_suffix": {
                "confidence": 0.85,
                "suffix": "-oulis",
                "stem": "georgi",
                "region": "Thessaly",
                "is_cypriot": False,
            },
            "first_name": {
                "confidence": 0.95,
                "canonical": "Ανδρούλλα",
                "match_type": "regional_diagnostic",
                "region": "Cyprus",
                "is_cypriot": True,
            },
            "semantic_prefix": None,
            "unicode": None,
        }

        agg = calculate_greek_confidence(results)

        assert agg["is_cypriot"] is True


class TestRegionalOriginExtraction:
    """Test regional origin extraction from signals."""

    def test_regional_origin_from_surname_suffix(self):
        """Regional origin extracted from surname suffix layer."""
        results = {
            "surname_suffix": {
                "confidence": 0.95,
                "suffix": "-opoulos",
                "stem": "papad",
                "region": "Peloponnese",
            },
            "first_name": None,
            "semantic_prefix": None,
            "unicode": None,
        }

        agg = calculate_greek_confidence(results)

        assert agg["regional_origin"] is not None
        assert agg["regional_origin"]["source"] == "surname_suffix"
        assert agg["regional_origin"]["region"] == "Peloponnese"

    def test_regional_origin_from_first_name(self):
        """Regional origin extracted from first name layer."""
        results = {
            "surname_suffix": None,
            "first_name": {
                "confidence": 0.95,
                "canonical": "Τσαμπίκος",
                "match_type": "regional_diagnostic",
                "region": "Rhodes",
                "exclusive": True,
            },
            "semantic_prefix": None,
            "unicode": None,
        }

        agg = calculate_greek_confidence(results)

        assert agg["regional_origin"] is not None
        assert agg["regional_origin"]["source"] == "first_name"
        assert agg["regional_origin"]["region"] == "Rhodes"

    def test_regional_origin_none_when_missing(self):
        """Regional origin is None when no region info in signals."""
        results = {
            "surname_suffix": {
                "confidence": 0.85,
                "suffix": "-tzis",
                "stem": "nikolaki",
                # No 'region' key
            },
            "first_name": None,
            "semantic_prefix": None,
            "unicode": None,
        }

        agg = calculate_greek_confidence(results)

        assert agg["regional_origin"] is None


class TestDualInterpretationResolution:
    """Test dual interpretation resolution logic."""

    def test_resolve_dual_higher_confidence_wins(self):
        """Dual interpretation: higher confidence wins."""
        layer1 = {
            "confidence": 0.75,
            "suffix": "-ou",
            "stem": "georgi",
            "layer": "surname_suffix",
        }
        layer2 = {
            "confidence": 0.85,
            "canonical": "Γεώργιος",
            "match_type": "direct",
            "layer": "first_name",
        }

        result = resolve_dual_interpretation(layer1, layer2, "georgiou")

        assert result["confidence"] == 0.85
        assert result["dual_interpretation"] is True
        assert result["primary_layer"] == "first_name"
        assert result["alternative"]["layer"] == "surname_suffix"
        assert result["alternative"]["details"] == layer1

    def test_resolve_dual_surname_wins_when_higher(self):
        """Dual interpretation: surname wins if higher confidence."""
        layer1 = {
            "confidence": 0.90,
            "suffix": "-ou",
            "stem": "loiz",
            "layer": "surname_suffix",
            "is_cypriot": True,
        }
        layer2 = {
            "confidence": 0.75,
            "canonical": "Λουίζα",
            "match_type": "direct",
            "layer": "first_name",
        }

        result = resolve_dual_interpretation(layer1, layer2, "loizou")

        assert result["confidence"] == 0.90
        assert result["dual_interpretation"] is True
        assert result["primary_layer"] == "surname_suffix"
        assert result["alternative"]["layer"] == "first_name"
        assert result["alternative"]["details"] == layer2

    def test_resolve_dual_equal_confidence_firstname_wins(self):
        """Dual interpretation: equal confidence, first name wins (>= not >)."""
        layer1 = {
            "confidence": 0.85,
            "suffix": "-ou",
            "stem": "georgi",
            "layer": "surname_suffix",
        }
        layer2 = {
            "confidence": 0.85,
            "canonical": "Γεώργιος",
            "match_type": "direct",
            "layer": "first_name",
        }

        result = resolve_dual_interpretation(layer1, layer2, "georgiou")

        # >= condition means first_name wins on tie
        assert result["primary_layer"] == "first_name"
        assert result["dual_interpretation"] is True

    def test_resolve_dual_only_layer1_returns_layer1(self):
        """Dual interpretation: only layer1 exists, returns layer1."""
        layer1 = {
            "confidence": 0.85,
            "suffix": "-oulis",
            "stem": "georgi",
            "layer": "surname_suffix",
        }
        layer2 = None

        result = resolve_dual_interpretation(layer1, layer2, "georgioulis")

        assert result == layer1

    def test_resolve_dual_only_layer2_returns_layer2(self):
        """Dual interpretation: only layer2 exists, returns layer2."""
        layer1 = None
        layer2 = {
            "confidence": 0.95,
            "canonical": "Γεώργιος",
            "match_type": "distinctive",
            "layer": "first_name",
        }

        result = resolve_dual_interpretation(layer1, layer2, "giorgos")

        assert result == layer2


class TestThresholdLogic:
    """Test is_greek and meets_production_threshold logic."""

    def test_is_greek_threshold_at_050(self):
        """is_greek is True when confidence >= 0.50."""
        results = {
            "surname_suffix": {
                "confidence": 0.50,
                "suffix": "-ou",
                "stem": "unknown",
                "region": "Cyprus/Feminine",
            },
            "first_name": None,
            "semantic_prefix": None,
            "unicode": None,
        }

        agg = calculate_greek_confidence(results)

        assert agg["confidence"] == 0.50
        assert agg["is_greek"] is True
        assert agg["confidence"] >= GREEK_DETECTION_THRESHOLD

    def test_is_greek_false_below_050(self):
        """is_greek is False when confidence < 0.50."""
        results = {
            "surname_suffix": None,
            "first_name": None,
            "semantic_prefix": None,
            "unicode": {
                "auto_pass": False,
                "confidence_boost": 0.40,
                "tier": "partial",
            },
        }

        agg = calculate_greek_confidence(results)

        assert agg["confidence"] == 0.40
        assert agg["is_greek"] is False
        assert agg["confidence"] < GREEK_DETECTION_THRESHOLD

    def test_production_threshold_at_060(self):
        """meets_production_threshold is True when confidence >= 0.60."""
        results = {
            "surname_suffix": {
                "confidence": 0.60,
                "suffix": "-ou",
                "stem": "georgi",
                "region": "Cyprus/Feminine",
                "is_cypriot": None,
                "cypriot_tier": "weak",
            },
            "first_name": None,
            "semantic_prefix": None,
            "unicode": None,
        }

        agg = calculate_greek_confidence(results)

        assert agg["confidence"] == 0.60
        assert agg["meets_production_threshold"] is True
        assert agg["confidence"] >= PRODUCTION_THRESHOLD

    def test_production_threshold_false_below_060(self):
        """meets_production_threshold is False when confidence < 0.60."""
        results = {
            "surname_suffix": None,
            "first_name": {
                "confidence": 0.55,
                "canonical": "Maria",
                "match_type": "high_collision",
                "corroborated": False,
            },
            "semantic_prefix": None,
            "unicode": None,
        }

        agg = calculate_greek_confidence(results)

        assert agg["confidence"] == 0.55
        assert agg["is_greek"] is True  # >= 0.50
        assert agg["meets_production_threshold"] is False  # < 0.60


class TestUnicodeBoostWithSignals:
    """Test unicode boost combining with other signals."""

    def test_unicode_boost_added_to_single_signal(self):
        """Unicode boost adds to signal confidence, still capped."""
        results = {
            "surname_suffix": {
                "confidence": 0.85,
                "suffix": "-oulis",
                "stem": "georgi",
                "region": "Thessaly",
            },
            "first_name": None,
            "semantic_prefix": None,
            "unicode": {
                "auto_pass": False,
                "confidence_boost": 0.40,
                "tier": "partial",
            },
        }

        agg = calculate_greek_confidence(results)

        # 0.85 + 0.40 = 1.25 -> capped to 0.99
        assert agg["confidence"] == 0.99
        assert len(agg["evidence"]) == 1

    def test_unicode_boost_with_multi_signal_still_capped(self):
        """Unicode boost + multi-signal boost both apply, capped at 0.99."""
        results = {
            "surname_suffix": {
                "confidence": 0.88,
                "suffix": "-idis",
                "stem": "georgi",
                "region": "Pontus/N.Greece",
            },
            "first_name": {
                "confidence": 0.85,
                "canonical": "Γεώργιος",
                "match_type": "direct",
            },
            "semantic_prefix": None,
            "unicode": {
                "auto_pass": False,
                "confidence_boost": 0.40,
                "tier": "partial",
            },
        }

        agg = calculate_greek_confidence(results)

        # max(0.88, 0.85) + 0.05 (multi-signal) + 0.40 (unicode)
        # = 1.33 -> capped to 0.99
        assert agg["confidence"] == 0.99
        assert len(agg["evidence"]) == 2
