"""
Unit tests for Layer 3: Semantic Prefix Detection

Tests the check_prefix() function which detects Greek semantic prefixes:
- Papa-/Pappa- (priest descendant) -> 0.85 confidence
- Hatzi-/Hadji-/Chatzi-/Xatzi-/Hatji- (pilgrim) -> 0.90 confidence
- Kara-/Cara- (Turkish black/brave) -> 0.80 confidence
- Konto-/Conto-/Kondo-/Condo- (short stature) -> 0.80 confidence

Requirements:
- 20 tests total
- Case-insensitive matching
- Minimum remainder length: 2 characters after prefix
- Exact confidence values (±0.00 tolerance)
"""

from vip_engine.layer3_prefix import check_prefix


class TestPapaPrefixDetection:
    """Test Papa- prefix detection (0.85 confidence)."""

    def test_papa_variant_lowercase(self):
        """Papa- prefix variant in lowercase."""
        result = check_prefix("papadopoulos")
        assert result is not None
        assert result["prefix"] == "papa"
        assert result["variant_matched"] == "papa"
        assert result["confidence"] == 0.85
        assert result["meaning"] == "priest descendant"
        assert result["remainder"] == "dopoulos"
        assert result["layer"] == "semantic_prefix"

    def test_pappa_variant_lowercase(self):
        """Pappa- prefix variant (double-p) in lowercase."""
        result = check_prefix("pappadakis")
        assert result is not None
        assert result["prefix"] == "papa"
        assert result["variant_matched"] == "pappa"
        assert result["confidence"] == 0.85
        assert result["remainder"] == "dakis"

    def test_papa_case_insensitive(self):
        """Papa- prefix detection is case-insensitive."""
        result = check_prefix("PapaGeorgiou")
        assert result is not None
        assert result["prefix"] == "papa"
        assert result["confidence"] == 0.85
        assert result["remainder"] == "georgiou"

    def test_papa_minimum_remainder_fail(self):
        """Papa- prefix rejected when remainder < 2 chars."""
        result = check_prefix("papax")
        assert result is None

    def test_papa_minimum_remainder_pass(self):
        """Papa- prefix accepted when remainder = 2 chars."""
        result = check_prefix("papaio")
        assert result is not None
        assert result["remainder"] == "io"


class TestHatziPrefixDetection:
    """Test Hatzi- prefix detection (0.90 confidence)."""

    def test_hatzi_variant_lowercase(self):
        """Hatzi- prefix variant in lowercase."""
        result = check_prefix("hatzidakis")
        assert result is not None
        assert result["prefix"] == "hatzi"
        assert result["variant_matched"] == "hatzi"
        assert result["confidence"] == 0.90
        assert result["meaning"] == "pilgrim"
        assert result["remainder"] == "dakis"

    def test_hadji_variant_lowercase(self):
        """Hadji- prefix variant in lowercase."""
        result = check_prefix("hadjisavvas")
        assert result is not None
        assert result["prefix"] == "hatzi"
        assert result["variant_matched"] == "hadji"
        assert result["confidence"] == 0.90
        assert result["remainder"] == "savvas"

    def test_chatzi_variant_lowercase(self):
        """Chatzi- prefix variant in lowercase."""
        result = check_prefix("chatzigeorgiou")
        assert result is not None
        assert result["prefix"] == "hatzi"
        assert result["variant_matched"] == "chatzi"
        assert result["confidence"] == 0.90

    def test_xatzi_variant_lowercase(self):
        """Xatzi- prefix variant in lowercase."""
        result = check_prefix("xatzinikolaou")
        assert result is not None
        assert result["prefix"] == "hatzi"
        assert result["variant_matched"] == "xatzi"
        assert result["confidence"] == 0.90

    def test_hatji_variant_lowercase(self):
        """Hatji- prefix variant in lowercase."""
        result = check_prefix("hatjimichael")
        assert result is not None
        assert result["prefix"] == "hatzi"
        assert result["variant_matched"] == "hatji"
        assert result["confidence"] == 0.90


class TestKaraPrefixDetection:
    """Test Kara- prefix detection (0.80 confidence)."""

    def test_kara_variant_lowercase(self):
        """Kara- prefix variant in lowercase."""
        result = check_prefix("karamanlis")
        assert result is not None
        assert result["prefix"] == "kara"
        assert result["variant_matched"] == "kara"
        assert result["confidence"] == 0.80
        assert result["meaning"] == "Turkish black/brave"
        assert result["remainder"] == "manlis"

    def test_cara_variant_lowercase(self):
        """Cara- prefix variant in lowercase."""
        result = check_prefix("caratheodori")
        assert result is not None
        assert result["prefix"] == "kara"
        assert result["variant_matched"] == "cara"
        assert result["confidence"] == 0.80
        assert result["remainder"] == "theodori"


class TestKontoPrefixDetection:
    """Test Konto- prefix detection (0.80 confidence)."""

    def test_konto_variant_lowercase(self):
        """Konto- prefix variant in lowercase."""
        result = check_prefix("kontopoulos")
        assert result is not None
        assert result["prefix"] == "konto"
        assert result["variant_matched"] == "konto"
        assert result["confidence"] == 0.80
        assert result["meaning"] == "short stature"
        assert result["remainder"] == "poulos"

    def test_conto_variant_lowercase(self):
        """Conto- prefix variant in lowercase."""
        result = check_prefix("contomichalos")
        assert result is not None
        assert result["prefix"] == "konto"
        assert result["variant_matched"] == "conto"
        assert result["confidence"] == 0.80

    def test_kondo_variant_lowercase(self):
        """Kondo- prefix variant in lowercase."""
        result = check_prefix("kondogeorgiou")
        assert result is not None
        assert result["prefix"] == "konto"
        assert result["variant_matched"] == "kondo"
        assert result["confidence"] == 0.80

    def test_condo_variant_lowercase(self):
        """Condo- prefix variant in lowercase."""
        result = check_prefix("condostavros")
        assert result is not None
        assert result["prefix"] == "konto"
        assert result["variant_matched"] == "condo"
        assert result["confidence"] == 0.80


class TestPrefixEdgeCases:
    """Test edge cases and validation rules."""

    def test_no_prefix_match(self):
        """Non-prefix token returns None."""
        result = check_prefix("georgios")
        assert result is None

    def test_token_preserves_original_case(self):
        """Original token case is preserved in result."""
        result = check_prefix("HatziGeorgiou")
        assert result is not None
        assert result["token"] == "HatziGeorgiou"
        # But matching is case-insensitive
        assert result["prefix"] == "hatzi"
        assert result["remainder"] == "georgiou"

    def test_exact_confidence_values_no_tolerance(self):
        """Confidence values must be exact (±0.00 tolerance)."""
        # Test all four prefix types for exact confidence
        papa_result = check_prefix("papanikolas")
        hatzi_result = check_prefix("hatzipavlos")
        kara_result = check_prefix("karaiskakis")
        konto_result = check_prefix("kontostavros")

        assert papa_result["confidence"] == 0.85  # Not 0.84999 or 0.85001
        assert hatzi_result["confidence"] == 0.90
        assert kara_result["confidence"] == 0.80
        assert konto_result["confidence"] == 0.80

    def test_shortest_valid_token(self):
        """Shortest valid token is prefix + 2 char remainder."""
        # Test minimum valid length for each prefix type
        papa = check_prefix("papaio")  # 4 + 2
        hatzi = check_prefix("hadjiab")  # 5 + 2
        kara = check_prefix("caraxy")  # 4 + 2
        konto = check_prefix("condoab")  # 5 + 2

        assert papa is not None and papa["remainder"] == "io"
        assert hatzi is not None and hatzi["remainder"] == "ab"
        assert kara is not None and kara["remainder"] == "xy"
        assert konto is not None and konto["remainder"] == "ab"
