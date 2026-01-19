"""
Regression tests for v3.2 fixes.
Per Constitution Article III: These tests MUST pass.

Tests verify:
1. ks→x transformation in normalizer
2. Gamma palatalization (no double-yi)
3. Gamma medial handling
4. Androulla confidence threshold
5. PRODUCTION_THRESHOLD value
6. Pattern ordering (-ou last)
"""

from vip_engine import PRODUCTION_THRESHOLD, detect_greek
from vip_engine.data.surname_patterns import SUFFIX_PATTERNS
from vip_engine.normalizer import normalize_complete


class TestV32Fixes:
    """Critical regression tests for v3.2 fixes."""

    def test_ks_to_x(self):
        """
        v3.2 fix: 'ks' → 'x' transformation in normalize_complete.
        Example: aleksis → alexis

        Critical for: First name matching (Alexis/Aleksis variants)
        """
        result = normalize_complete("aleksis")
        assert result == "alexis", f"Expected 'alexis', got '{result}'"

        # Additional test cases
        assert normalize_complete("aleksandros") == "alexandros"
        assert normalize_complete("aleksia") == "alexia"
        assert normalize_complete("nikolas") == "nikolas"  # no ks, unchanged

    def test_gamma_no_double(self):
        """
        v3.2 fix: Gamma palatalization should not create double-yi.
        Example: yiannis → yianis (not yiianis)

        Critical for: Preventing false negatives on common names
        """
        result = normalize_complete("yiannis")
        assert result == "yianis", f"Expected 'yianis', got '{result}'"

        # Verify no double-yi in output
        assert "yii" not in result, "Double-yi detected in normalization"

        # Additional test cases
        assert normalize_complete("yiorgos") == "yiorgos"  # already yi-, no change
        assert normalize_complete("giorgos") == "yiorgos"  # gi→yi
        assert "yii" not in normalize_complete("giorgos")

    def test_gamma_medial(self):
        """
        v3.2 fix: Gamma palatalization word-initial only.
        Example: kaloyiannis should not have 'yiia' in middle

        Critical for: Preventing over-normalization of medial gamma
        """
        result = normalize_complete("kaloyiannis")
        assert "yiia" not in result, f"Unexpected 'yiia' in '{result}'"

        # Verify word-initial gamma still works
        assert normalize_complete("yiannis") == "yianis"
        assert normalize_complete("giorgos") == "yiorgos"

        # Verify medial gamma preservation
        result_kalo = normalize_complete("kaloyiannis")
        assert (
            result_kalo == "kaloyianis"
        ), f"Expected 'kaloyianis', got '{result_kalo}'"

    def test_androulla(self):
        """
        v3.2 fix: Androulla should meet confidence threshold.
        Example: androulla_adventures should have confidence ≥ 0.85

        Critical for: Cypriot feminine name detection
        """
        result = detect_greek("androulla_adventures")

        assert (
            result.confidence >= 0.85
        ), f"Expected confidence ≥ 0.85, got {result.confidence}"
        assert result.is_greek, "androulla should be detected as Greek"
        assert (
            result.meets_production_threshold
        ), "androulla should meet production threshold"

        # Verify evidence includes first_name layer
        evidence_layers = [e.layer.value for e in result.evidence]
        assert (
            "first_name" in evidence_layers
        ), f"Expected first_name evidence, got {evidence_layers}"

    def test_threshold(self):
        """
        v3.2 fix: PRODUCTION_THRESHOLD must be exactly 0.60

        Critical for: Production deployment filtering
        """
        assert (
            PRODUCTION_THRESHOLD == 0.60
        ), f"Expected PRODUCTION_THRESHOLD == 0.60, got {PRODUCTION_THRESHOLD}"

        # Verify it's used correctly in detection
        # Test case at threshold boundary
        result_at_threshold = detect_greek("nikos")  # Should be ~0.95
        if result_at_threshold.confidence >= 0.60:
            assert (
                result_at_threshold.meets_production_threshold
            ), "meets_production_threshold should be True when confidence ≥ 0.60"

        # Test case below threshold (if we can construct one)
        # For now, just verify the constant is correct

    def test_pattern_ordering(self):
        """
        v3.2 fix: -ou MUST be last in SUFFIX_PATTERNS.

        Critical for: Preventing premature -ou matches before longer suffixes
        Example: Must match -opoulos before -ou in 'papadopoulos'
        """
        # Extract suffix identifiers from patterns
        suffix_names = [pattern[1] for pattern in SUFFIX_PATTERNS]

        # Verify -ou is last
        assert (
            suffix_names[-1] == "-ou"
        ), f"Expected '-ou' to be last suffix, but last is '{suffix_names[-1]}'"

        # Verify no -ou variants appear before the final position
        ou_positions = [
            i for i, name in enumerate(suffix_names) if "ou" in name and name in ["-ou"]
        ]
        if ou_positions:
            expected_pos = len(suffix_names) - 1
            assert ou_positions == [expected_pos], (
                f"-ou appears at positions {ou_positions}, "
                f"should only be at position {expected_pos}"
            )

        # Verify longest-first ordering for critical patterns
        # Check that -opoulos (length 7) comes before -ou (length 2)
        opoulos_idx = next(
            i for i, name in enumerate(suffix_names) if name == "-opoulos"
        )
        ou_idx = next(i for i, name in enumerate(suffix_names) if name == "-ou")
        assert (
            opoulos_idx < ou_idx
        ), f"-opoulos (idx {opoulos_idx}) must come before -ou (idx {ou_idx})"

        # Verify pattern actually matches -opoulos correctly
        from vip_engine.layer1_surname import check_surname_suffix

        result = check_surname_suffix("papadopoulos")
        assert result is not None, "papadopoulos should match"
        assert (
            result["suffix"] == "-opoulos"
        ), f"Expected '-opoulos', got '{result['suffix']}'"


class TestV32EdgeCases:
    """Additional edge cases uncovered during v3.2 development."""

    def test_ks_at_word_start(self):
        """Test ks→x transformation at word start (rare but possible)."""
        result = normalize_complete("ksenofon")
        assert result == "xenofon", f"Expected 'xenofon', got '{result}'"

    def test_ks_at_word_end(self):
        """Test ks→x transformation at word end."""
        result = normalize_complete("alexiks")  # hypothetical
        assert result == "alexix", f"Expected 'alexix', got '{result}'"

    def test_multiple_gamma_forms(self):
        """Test handling of multiple gamma forms in one token."""
        # yiannis has yi- at start, nn in middle
        result = normalize_complete("yiannopoulos")
        assert "yii" not in result, "No double-yi should appear"
        # After degemination, should be yianopoulos
        assert result == "yianopoulos", f"Expected 'yianopoulos', got '{result}'"

    def test_androulla_variants(self):
        """Test Androulla and common variants."""
        # Main form
        result1 = detect_greek("androulla")
        assert result1.confidence >= 0.85

        # With surname
        result2 = detect_greek("androulla_savva")
        assert result2.confidence >= 0.90  # Multi-signal boost

        # With underscore separator
        result3 = detect_greek("androulla_adventures")
        assert result3.confidence >= 0.85

    def test_threshold_boundary_cases(self):
        """Test confidence values near PRODUCTION_THRESHOLD."""
        # Test a username that should be just above threshold
        result_above = detect_greek("nikos")  # Should be ~0.95
        assert result_above.meets_production_threshold

        # Verify threshold logic is correct
        assert PRODUCTION_THRESHOLD == 0.60

        # Test that meets_production_threshold flag is set correctly
        if result_above.confidence >= PRODUCTION_THRESHOLD:
            assert result_above.meets_production_threshold
        else:
            assert not result_above.meets_production_threshold
