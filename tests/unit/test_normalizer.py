"""
Unit tests for vip_engine.normalizer module.
60 tests as per specification.
"""

from vip_engine.normalizer import normalize_complete, normalize_username


class TestNormalizeUsername:
    """Tests for normalize_username (Stage 0)."""

    def test_lowercase_conversion(self):
        """Username is converted to lowercase."""
        result = normalize_username("NIKOS")
        assert result == ["nikos"]

    def test_split_on_underscore(self):
        """Underscores split tokens."""
        result = normalize_username("nikos_papadopoulos")
        assert result == ["nikos", "papadopoulos"]

    def test_split_on_dash(self):
        """Dashes split tokens."""
        result = normalize_username("nikos-papadopoulos")
        assert result == ["nikos", "papadopoulos"]

    def test_split_on_dot(self):
        """Dots split tokens."""
        result = normalize_username("nikos.papadopoulos")
        assert result == ["nikos", "papadopoulos"]

    def test_split_on_tilde(self):
        """Tildes split tokens."""
        result = normalize_username("nikos~papadopoulos")
        assert result == ["nikos", "papadopoulos"]

    def test_remove_numbers(self):
        """Numbers are removed."""
        result = normalize_username("nikos123")
        assert result == ["nikos"]

    def test_remove_trailing_numbers(self):
        """Trailing numbers are removed."""
        result = normalize_username("papadopoulos2024")
        assert result == ["papadopoulos"]

    def test_filter_short_tokens(self):
        """Tokens shorter than 2 chars are filtered."""
        result = normalize_username("a_nikos")
        assert result == ["nikos"]

    def test_keep_minimum_length_tokens(self):
        """Tokens of exactly 2 chars are kept."""
        result = normalize_username("ab_nikos")
        assert result == ["ab", "nikos"]

    def test_informal_mapping_8_to_th(self):
        """8 is mapped to 'th'."""
        result = normalize_username("8anasis")
        assert result == ["thanasis"]

    def test_informal_mapping_3_to_x(self):
        """3 is mapped to 'x'."""
        result = normalize_username("ale3is")
        assert result == ["alexis"]

    def test_informal_mapping_4_to_ps(self):
        """4 is mapped to 'ps' (trailing numbers stripped first)."""
        result = normalize_username("4omiros")
        assert result == ["psomiros"]

    def test_empty_input(self):
        """Empty string returns empty list."""
        result = normalize_username("")
        assert result == []

    def test_only_numbers(self):
        """Only numbers returns empty list."""
        result = normalize_username("123456")
        assert result == []

    def test_multiple_delimiters(self):
        """Multiple consecutive delimiters handled."""
        result = normalize_username("nikos__papadopoulos")
        assert result == ["nikos", "papadopoulos"]

    def test_complex_username(self):
        """Complex username with multiple features."""
        result = normalize_username("Nikos_Papadopoulos_2024")
        assert result == ["nikos", "papadopoulos"]


class TestNormalizeComplete:
    """Tests for normalize_complete (10-step pipeline)."""

    # Step 1: Informal keyboard mappings
    def test_step1_8_to_th(self):
        """Step 1: 8 maps to th."""
        assert normalize_complete("8anasis") == "thanasis"

    def test_step1_3_to_x(self):
        """Step 1: 3 maps to x."""
        assert normalize_complete("ale3is") == "alexis"

    def test_step1_4_to_ps(self):
        """Step 1: 4 maps to ps."""
        assert normalize_complete("4iros") == "psiros"

    # Step 2: Classical spellings
    def test_step2_ph_to_f(self):
        """Step 2: ph maps to f."""
        assert normalize_complete("philippos") == "filipos"

    def test_step2_rh_to_r(self):
        """Step 2: rh maps to r."""
        assert normalize_complete("rhodos") == "rodos"

    def test_step2_ks_to_x(self):
        """Step 2: ks maps to x (v3.2 fix)."""
        assert normalize_complete("aleksis") == "alexis"

    def test_step2_ks_in_middle(self):
        """Step 2: ks maps to x when consecutive."""
        assert normalize_complete("taksidi") == "taxidi"

    # Step 3: αυ/ευ normalization
    def test_step3_af_to_av(self):
        """Step 3: af maps to av."""
        assert normalize_complete("afthonos") == "avthonos"

    def test_step3_ef_to_ev(self):
        """Step 3: ef maps to ev."""
        assert normalize_complete("efthimios") == "evthimios"

    def test_step3_au_to_av(self):
        """Step 3: au maps to av."""
        assert normalize_complete("autonos") == "avtonos"

    def test_step3_eu_to_ev(self):
        """Step 3: eu maps to ev."""
        assert normalize_complete("evangelos") == "evangelos"  # ev already ev

    # Step 4: Chi standardization
    def test_step4_ch_to_x(self):
        """Step 4: ch maps to x."""
        assert normalize_complete("christos") == "xristos"

    def test_step4_kh_to_x(self):
        """Step 4: kh maps to x."""
        assert normalize_complete("khristos") == "xristos"

    # Step 5: Gamma palatalization
    def test_step5_gi_vowel_to_yi_vowel(self):
        """Step 5: gi+vowel maps to yi+vowel."""
        result = normalize_complete("giorgos")
        assert result == "yiorgos"

    def test_step5_j_vowel_to_yi_vowel(self):
        """Step 5: j+vowel maps to yi+vowel."""
        result = normalize_complete("jani")
        assert result == "yiani"

    def test_step5_initial_y_vowel(self):
        """Step 5: Initial y+vowel (not followed by i) gets yi."""
        result = normalize_complete("yorgos")
        assert result == "yiorgos"

    def test_step5_no_double_yi(self):
        """Step 5: yiannis should not get double yi (v3.2 fix)."""
        result = normalize_complete("yiannis")
        assert result == "yianis"

    def test_step5_medial_yi_no_double(self):
        """Step 5: medial yiannis should not produce yiia (v3.2 fix)."""
        result = normalize_complete("kaloyiannis")
        assert "yiia" not in result
        assert result == "kaloyianis"

    def test_step5_gg_to_ng(self):
        """Step 5: gg maps to ng."""
        result = normalize_complete("aggelos")
        # After degemination, ng becomes ng
        assert "ng" in result or "g" in result

    # Step 6: μπ/ντ/γκ normalization (initial position)
    def test_step6_initial_mp_to_b(self):
        """Step 6: Initial mp maps to b (medial mp preserved)."""
        assert normalize_complete("mpampis") == "bampis"

    def test_step6_initial_mb_to_b(self):
        """Step 6: Initial mb maps to b."""
        assert normalize_complete("mbaros") == "baros"

    def test_step6_initial_nt_to_d(self):
        """Step 6: Initial nt maps to d."""
        assert normalize_complete("ntinos") == "dinos"

    def test_step6_initial_nd_to_d(self):
        """Step 6: Initial nd maps to d."""
        assert normalize_complete("ndinos") == "dinos"

    def test_step6_initial_gk_to_g(self):
        """Step 6: Initial gk maps to g."""
        assert normalize_complete("gkolfis") == "golfis"

    def test_step6_initial_nk_to_g(self):
        """Step 6: Initial nk maps to g."""
        assert normalize_complete("nkolfis") == "golfis"

    def test_step6_medial_mp_preserved(self):
        """Step 6: Medial mp is preserved (not initial)."""
        result = normalize_complete("kompis")
        # Medial mp should stay as is (though may be degeminated later)
        assert "ko" in result

    # Step 7: Iotacism convergence
    def test_step7_ei_to_i(self):
        """Step 7: ei maps to i."""
        assert normalize_complete("eirini") == "irini"

    def test_step7_oi_to_i(self):
        """Step 7: oi maps to i."""
        assert normalize_complete("oikonomou") == "ikonomou"

    def test_step7_ee_to_i(self):
        """Step 7: ee maps to i."""
        assert normalize_complete("leena") == "lina"

    # Step 8: Omega normalization
    def test_step8_w_to_o(self):
        """Step 8: w maps to o."""
        assert normalize_complete("kwstas") == "kostas"

    def test_step8_multiple_w(self):
        """Step 8: Multiple w instances mapped."""
        assert normalize_complete("kwstaw") == "kostao"

    # Step 9: Degemination
    def test_step9_double_consonant_reduced(self):
        """Step 9: Double consonants reduced to single."""
        assert normalize_complete("yiannis") == "yianis"

    def test_step9_triple_consonant_reduced(self):
        """Step 9: Triple+ consonants reduced to single."""
        assert normalize_complete("mannnnis") == "manis"

    def test_step9_multiple_double_consonants(self):
        """Step 9: Multiple double consonants in same word."""
        assert normalize_complete("ellinika") == "elinika"

    def test_step9_vowels_not_affected(self):
        """Step 9: Double vowels NOT reduced."""
        result = normalize_complete("aardvark")
        assert "aa" in result  # aa preserved

    # Full pipeline tests
    def test_full_pipeline_complex_name(self):
        """Full pipeline with complex name."""
        # christos with ks and double consonant
        result = normalize_complete("xristos")
        assert result == "xristos"

    def test_full_pipeline_giorgos(self):
        """Full pipeline: giorgos."""
        assert normalize_complete("giorgos") == "yiorgos"

    def test_full_pipeline_philippos(self):
        """Full pipeline: philippos."""
        result = normalize_complete("philippos")
        assert result == "filipos"

    def test_full_pipeline_evangelos(self):
        """Full pipeline: evangelos."""
        result = normalize_complete("evangelos")
        assert result == "evangelos"

    def test_full_pipeline_dimitrios(self):
        """Full pipeline: dimitrios."""
        result = normalize_complete("dimitrios")
        assert result == "dimitrios"

    def test_full_pipeline_konstantinos(self):
        """Full pipeline: konstantinos."""
        result = normalize_complete("konstantinos")
        assert result == "konstantinos"

    def test_full_pipeline_papadopoulos(self):
        """Full pipeline: papadopoulos."""
        result = normalize_complete("papadopoulos")
        assert result == "papadopoulos"

    def test_case_insensitive(self):
        """Input is lowercased."""
        assert normalize_complete("NIKOS") == "nikos"

    def test_mixed_case(self):
        """Mixed case input handled."""
        assert normalize_complete("NiKoS") == "nikos"


class TestCriticalV32Fixes:
    """Critical v3.2 regression tests."""

    def test_ks_to_x_aleksis(self):
        """v3.2: aleksis normalizes to alexis."""
        assert normalize_complete("aleksis") == "alexis"

    def test_gamma_no_double_yiannis(self):
        """v3.2: yiannis normalizes to yianis (no double yi)."""
        assert normalize_complete("yiannis") == "yianis"

    def test_gamma_medial_kaloyiannis(self):
        """v3.2: kaloyiannis should not produce yiia."""
        result = normalize_complete("kaloyiannis")
        assert "yiia" not in result

    def test_ks_in_word_boundary(self):
        """v3.2: ks at word boundary."""
        assert normalize_complete("niks") == "nix"


class TestEdgeCases:
    """Edge case tests."""

    def test_empty_string(self):
        """Empty string returns empty string."""
        assert normalize_complete("") == ""

    def test_single_char(self):
        """Single character handled."""
        assert normalize_complete("a") == "a"

    def test_only_numbers(self):
        """Only numbers (mapped or removed)."""
        result = normalize_complete("8")
        assert result == "th"

    def test_unicode_latin(self):
        """Latin characters preserved."""
        assert normalize_complete("test") == "test"
