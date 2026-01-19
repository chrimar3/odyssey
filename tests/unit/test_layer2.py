"""
Unit tests for vip_engine.layer2_firstname module.
100 tests (meets requirement exactly).

Test Breakdown:
- TestFirstNameIndexDirectLookup: 15 tests
  (normalized and original lookup)
- TestDistinctiveGreekSpellings: 12 tests
  (0.95 confidence via get_first_name_confidence)
- TestRegionalDiagnosticNames: 12 tests
  (Cyprus, Rhodes, Crete, Cephalonia - NOT in FIRST_NAME_INDEX)
- TestConvergentDiminutives: 8 tests
  (takis, sakis, makis, lakis - NOT in FIRST_NAME_INDEX)
- TestHighCollisionNamesCorroboration: 15 tests
  (0.80 with surname, 0.55 without via get_first_name_confidence)
- TestDiasporaConfidence: 6 tests
  (confidence via get_first_name_confidence when in FIRST_NAME_INDEX)
- TestPhoneticNormalization: 10 tests (matching through normalization)
- TestConfidenceValuesExactMatch: 10 tests (±0.00 tolerance)
- TestMatchTypeClassification: 7 tests (direct when in FIRST_NAME_INDEX)
- TestAdditionalFunctionality: 5 tests (no match, case sensitivity, etc.)

IMPORTANT NOTE ON IMPLEMENTATION:
The detection flow has a critical design: FIRST_NAME_INDEX is checked FIRST
(steps 2). If a name is in FIRST_NAME_INDEX, it will:
1. Match as 'direct' type (from step 2)
2. Get confidence from get_first_name_confidence() which checks:
   - DISTINCTIVE_GREEK_SPELLINGS → 0.95
   - HIGH_COLLISION_NAMES → 0.80 (with surname) or 0.55 (without)
   - Default → 0.85

Steps 3-7 are only reached if the name is NOT in FIRST_NAME_INDEX.
Since most names (including roula, james, ian, etc.) ARE in FIRST_NAME_INDEX,
they get 'direct' match_type with confidence from get_first_name_confidence().

Only names NOT in FIRST_NAME_INDEX reach the special match types:
- 'regional_diagnostic' (step 4)
- 'convergent_diminutive' (step 5) - for diminutives NOT in index
- 'high_collision' (step 6) - for names NOT in index
- 'diaspora' (step 7) - for names NOT in index

Coverage:
1. FIRST_NAME_INDEX direct lookup (normalized and original forms)
2. DISTINCTIVE_GREEK_SPELLINGS detection via
   get_first_name_confidence (0.95)
3. REGIONAL_DIAGNOSTIC_NAMES (only those NOT in FIRST_NAME_INDEX)
4. CONVERGENT_DIMINUTIVES (only those NOT in FIRST_NAME_INDEX)
5. HIGH_COLLISION_NAMES with corroboration via get_first_name_confidence
6. DIASPORA_CONFIDENCE via get_first_name_confidence when in
   FIRST_NAME_INDEX
7. Phonetic normalization matching (normalize_complete integration)
8. Confidence values exact match (±0.00 tolerance, no approximations)
"""

from vip_engine.layer2_firstname import check_first_name


class TestFirstNameIndexDirectLookup:
    """Tests for direct FIRST_NAME_INDEX lookup - normalized and original."""

    def test_georgios_normalized_lookup(self):
        """'giorgos' normalizes to 'yiorgos' and matches in FIRST_NAME_INDEX."""
        result = check_first_name("giorgos")
        assert result is not None
        assert result["canonical"] == "Γεώργιος"
        assert result["match_type"] == "direct"  # Matched in FIRST_NAME_INDEX (step 2)
        assert (
            result["confidence"] == 0.95
        )  # From get_first_name_confidence (giorgos in DISTINCTIVE)

    def test_ioannis_normalized_lookup(self):
        """'giannis' matches directly in FIRST_NAME_INDEX."""
        result = check_first_name("giannis")
        assert result is not None
        assert result["canonical"] == "Ιωάννης"
        assert result["match_type"] == "direct"
        assert result["confidence"] == 0.95  # giannis in DISTINCTIVE

    def test_dimitrios_direct_lookup(self):
        """'dimitris' in FIRST_NAME_INDEX gets confidence via DISTINCTIVE check."""
        result = check_first_name("dimitris")
        assert result is not None
        assert result["canonical"] == "Δημήτριος"
        assert result["confidence"] == 0.95  # dimitris in DISTINCTIVE

    def test_konstantinos_variant_lookup(self):
        """'kostas' in FIRST_NAME_INDEX and DISTINCTIVE."""
        result = check_first_name("kostas")
        assert result is not None
        assert result["canonical"] == "Κωνσταντίνος"
        assert result["confidence"] == 0.95  # kostas in DISTINCTIVE

    def test_nikolaos_variant_lookup(self):
        """'nikos' in FIRST_NAME_INDEX and DISTINCTIVE."""
        result = check_first_name("nikos")
        assert result is not None
        assert result["canonical"] == "Νικόλαος"
        assert result["confidence"] == 0.95  # nikos in DISTINCTIVE

    def test_vasileios_variant_lookup(self):
        """'vasilis' in FIRST_NAME_INDEX and DISTINCTIVE."""
        result = check_first_name("vasilis")
        assert result is not None
        assert result["canonical"] == "Βασίλειος"
        assert result["confidence"] == 0.95  # vasilis in DISTINCTIVE

    def test_panagiotis_variant_lookup(self):
        """'panagiotis' in FIRST_NAME_INDEX and DISTINCTIVE."""
        result = check_first_name("panagiotis")
        assert result is not None
        assert result["canonical"] == "Παναγιώτης"
        assert result["confidence"] == 0.95  # panagiotis in DISTINCTIVE

    def test_christos_variant_lookup(self):
        """'christos' in FIRST_NAME_INDEX and DISTINCTIVE."""
        result = check_first_name("christos")
        assert result is not None
        assert result["canonical"] == "Χρήστος"
        assert result["confidence"] == 0.95  # christos in DISTINCTIVE

    def test_athanasios_variant_lookup(self):
        """'thanasis' in FIRST_NAME_INDEX and DISTINCTIVE."""
        result = check_first_name("thanasis")
        assert result is not None
        assert result["canonical"] == "Αθανάσιος"
        assert result["confidence"] == 0.95  # thanasis in DISTINCTIVE

    def test_michail_variant_lookup(self):
        """'michalis' in FIRST_NAME_INDEX and DISTINCTIVE."""
        result = check_first_name("michalis")
        assert result is not None
        assert result["canonical"] == "Μιχαήλ"
        assert result["confidence"] == 0.95  # michalis in DISTINCTIVE

    def test_eleni_variant_lookup(self):
        """'eleni' in FIRST_NAME_INDEX and DISTINCTIVE."""
        result = check_first_name("eleni")
        assert result is not None
        assert result["canonical"] == "Ελένη"
        assert result["confidence"] == 0.95  # eleni in DISTINCTIVE

    def test_vasiliki_variant_lookup(self):
        """'vasiliki' in FIRST_NAME_INDEX and DISTINCTIVE."""
        result = check_first_name("vasiliki")
        assert result is not None
        assert result["canonical"] == "Βασιλική"
        assert result["confidence"] == 0.95  # vasiliki in DISTINCTIVE

    def test_dimitra_variant_lookup(self):
        """'dimitra' in FIRST_NAME_INDEX and DISTINCTIVE."""
        result = check_first_name("dimitra")
        assert result is not None
        assert result["canonical"] == "Δήμητρα"
        assert result["confidence"] == 0.95  # dimitra in DISTINCTIVE

    def test_panagiota_variant_lookup(self):
        """'panagiota' in FIRST_NAME_INDEX and DISTINCTIVE."""
        result = check_first_name("panagiota")
        assert result is not None
        assert result["canonical"] == "Παναγιώτα"
        assert result["confidence"] == 0.95  # panagiota in DISTINCTIVE

    def test_original_form_lookup(self):
        """
        'george' in FIRST_NAME_INDEX, also in HIGH_COLLISION
        (confidence depends on surname).
        """
        result = check_first_name("george", has_greek_surname=False)
        assert result is not None
        assert result["canonical"] == "Γεώργιος"
        # Matched in FIRST_NAME_INDEX
        assert result["match_type"] == "direct"
        # george is in HIGH_COLLISION_NAMES, so confidence depends on surname
        assert result["confidence"] == 0.55  # No surname corroboration


class TestDistinctiveGreekSpellings:
    """
    Tests for DISTINCTIVE_GREEK_SPELLINGS confidence via
    get_first_name_confidence.
    """

    def test_giorgos_gets_095_confidence(self):
        """
        'giorgos' in DISTINCTIVE_GREEK_SPELLINGS → 0.95 via
        get_first_name_confidence.
        """
        result = check_first_name("giorgos")
        assert result is not None
        assert result["confidence"] == 0.95

    def test_yiorgos_gets_095_confidence(self):
        """'yiorgos' in DISTINCTIVE_GREEK_SPELLINGS → 0.95."""
        result = check_first_name("yiorgos")
        assert result is not None
        assert result["confidence"] == 0.95

    def test_giannis_gets_095_confidence(self):
        """'giannis' in DISTINCTIVE_GREEK_SPELLINGS → 0.95."""
        result = check_first_name("giannis")
        assert result is not None
        assert result["confidence"] == 0.95

    def test_yannis_gets_095_confidence(self):
        """'yannis' in DISTINCTIVE_GREEK_SPELLINGS → 0.95."""
        result = check_first_name("yannis")
        assert result is not None
        assert result["confidence"] == 0.95

    def test_nikos_gets_095_confidence(self):
        """'nikos' in DISTINCTIVE_GREEK_SPELLINGS → 0.95."""
        result = check_first_name("nikos")
        assert result is not None
        assert result["confidence"] == 0.95

    def test_dimitris_gets_095_confidence(self):
        """'dimitris' in DISTINCTIVE_GREEK_SPELLINGS → 0.95."""
        result = check_first_name("dimitris")
        assert result is not None
        assert result["confidence"] == 0.95

    def test_kostas_gets_095_confidence(self):
        """'kostas' in DISTINCTIVE_GREEK_SPELLINGS → 0.95."""
        result = check_first_name("kostas")
        assert result is not None
        assert result["confidence"] == 0.95

    def test_vasilis_gets_095_confidence(self):
        """'vasilis' in DISTINCTIVE_GREEK_SPELLINGS → 0.95."""
        result = check_first_name("vasilis")
        assert result is not None
        assert result["confidence"] == 0.95

    def test_panos_gets_095_confidence(self):
        """'panos' in DISTINCTIVE_GREEK_SPELLINGS → 0.95."""
        result = check_first_name("panos")
        assert result is not None
        assert result["confidence"] == 0.95

    def test_xristos_gets_095_confidence(self):
        """'xristos' in DISTINCTIVE_GREEK_SPELLINGS → 0.95."""
        result = check_first_name("xristos")
        assert result is not None
        assert result["confidence"] == 0.95

    def test_vasiliki_female_gets_095_confidence(self):
        """'vasiliki' (female) in DISTINCTIVE_GREEK_SPELLINGS → 0.95."""
        result = check_first_name("vasiliki")
        assert result is not None
        assert result["confidence"] == 0.95

    def test_dimitra_female_gets_095_confidence(self):
        """'dimitra' (female) in DISTINCTIVE_GREEK_SPELLINGS → 0.95."""
        result = check_first_name("dimitra")
        assert result is not None
        assert result["confidence"] == 0.95


class TestRegionalDiagnosticNames:
    """
    Tests for REGIONAL_DIAGNOSTIC_NAMES - only those NOT in
    FIRST_NAME_INDEX reach step 4.
    """

    def test_androulla_cyprus_exclusive(self):
        """
        'androulla' → Cyprus, 0.95, exclusive=True
        (NOT in FIRST_NAME_INDEX).
        """
        result = check_first_name("androulla")
        assert result is not None
        assert result["confidence"] == 0.95
        assert result["match_type"] == "regional_diagnostic"
        assert result["region"] == "Cyprus"
        assert result["exclusive"] is True

    def test_yiorkis_cyprus_exclusive(self):
        """'yiorkis' → Cyprus, 0.95, exclusive=True."""
        result = check_first_name("yiorkis")
        assert result is not None
        assert result["confidence"] == 0.95
        assert result["region"] == "Cyprus"
        assert result["exclusive"] is True

    def test_styllis_cyprus_strong(self):
        """'styllis' → Cyprus, 0.90, exclusive=False."""
        result = check_first_name("styllis")
        assert result is not None
        assert result["confidence"] == 0.90
        assert result["region"] == "Cyprus"
        assert result["exclusive"] is False

    def test_tsambikos_rhodes_exclusive(self):
        """'tsambikos' → Rhodes, 0.95, exclusive=True."""
        result = check_first_name("tsambikos")
        assert result is not None
        assert result["confidence"] == 0.95
        assert result["region"] == "Rhodes"
        assert result["exclusive"] is True

    def test_tsampikos_rhodes_exclusive(self):
        """'tsampikos' (variant) → Rhodes, 0.95, exclusive=True."""
        result = check_first_name("tsampikos")
        assert result is not None
        assert result["confidence"] == 0.95
        assert result["region"] == "Rhodes"

    def test_tsampika_rhodes_female(self):
        """'tsampika' (female) → Rhodes, 0.95, exclusive=True."""
        result = check_first_name("tsampika")
        assert result is not None
        assert result["confidence"] == 0.95
        assert result["region"] == "Rhodes"

    def test_manousos_crete_exclusive(self):
        """'manousos' → Crete, 0.95, exclusive=True."""
        result = check_first_name("manousos")
        assert result is not None
        assert result["confidence"] == 0.95
        assert result["region"] == "Crete"
        assert result["exclusive"] is True

    def test_manolis_crete_strong(self):
        """'manolis' → Crete, 0.85, exclusive=False."""
        result = check_first_name("manolis")
        assert result is not None
        assert result["confidence"] == 0.85
        assert result["region"] == "Crete"
        assert result["exclusive"] is False

    def test_sifis_crete_strong(self):
        """'sifis' → Crete, 0.90, exclusive=False."""
        result = check_first_name("sifis")
        assert result is not None
        assert result["confidence"] == 0.90
        assert result["region"] == "Crete"

    def test_gerasimos_cephalonia(self):
        """'gerasimos' → Cephalonia, 0.95, exclusive=False."""
        result = check_first_name("gerasimos")
        assert result is not None
        assert result["confidence"] == 0.95
        assert result["region"] == "Cephalonia"
        assert result["exclusive"] is False

    def test_gerasimia_cephalonia_female(self):
        """'gerasimia' (female) → Cephalonia, 0.95."""
        result = check_first_name("gerasimia")
        assert result is not None
        assert result["confidence"] == 0.95
        assert result["region"] == "Cephalonia"

    def test_stratis_lesbos(self):
        """'stratis' → Lesbos, 0.90, exclusive=False."""
        result = check_first_name("stratis")
        assert result is not None
        assert result["confidence"] == 0.90
        assert result["region"] == "Lesbos"
        assert result["exclusive"] is False


class TestConvergentDiminutives:
    """
    Tests for CONVERGENT_DIMINUTIVES - these diminutives are NOT in
    FIRST_NAME_INDEX.
    NOTE: takis, sakis, makis, lakis are NOT in FIRST_NAME_INDEX,
    so they reach step 5.
    roula, koula, voula, soula ARE in FIRST_NAME_INDEX (mapped to
    their base forms).
    """

    def test_takis_convergent_diminutive(self):
        """
        'takis' NOT in FIRST_NAME_INDEX → reaches step 5,
        gets convergent_diminutive match.
        """
        result = check_first_name("takis")
        assert result is not None
        assert result["match_type"] == "convergent_diminutive"
        assert result["confidence"] == 0.50  # Low due to ambiguity
        assert result["ambiguous"] is True
        assert isinstance(result["canonical"], list)  # Multiple possible base names

    def test_sakis_convergent_diminutive(self):
        """'sakis' → convergent_diminutive, 0.50."""
        result = check_first_name("sakis")
        assert result is not None
        assert result["match_type"] == "convergent_diminutive"
        assert result["confidence"] == 0.50

    def test_makis_convergent_diminutive(self):
        """'makis' → convergent_diminutive, 0.50."""
        result = check_first_name("makis")
        assert result is not None
        assert result["match_type"] == "convergent_diminutive"
        assert result["confidence"] == 0.50

    def test_lakis_convergent_diminutive(self):
        """'lakis' → convergent_diminutive, 0.50."""
        result = check_first_name("lakis")
        assert result is not None
        assert result["match_type"] == "convergent_diminutive"
        assert result["confidence"] == 0.50

    def test_roula_in_index_gets_default_confidence(self):
        """
        'roula' in FIRST_NAME_INDEX → 0.85
        (also in CONVERGENT, but INDEX checked first).
        """
        result = check_first_name("roula")
        assert result is not None
        assert result["confidence"] == 0.85
        assert result["match_type"] == "direct"

    def test_koula_in_index_gets_default_confidence(self):
        """'koula' in FIRST_NAME_INDEX → 0.85."""
        result = check_first_name("koula")
        assert result is not None
        assert result["confidence"] == 0.85

    def test_voula_in_index_gets_default_confidence(self):
        """'voula' in FIRST_NAME_INDEX → 0.85."""
        result = check_first_name("voula")
        assert result is not None
        assert result["confidence"] == 0.85

    def test_soula_in_index_gets_default_confidence(self):
        """'soula' in FIRST_NAME_INDEX → 0.85."""
        result = check_first_name("soula")
        assert result is not None
        assert result["confidence"] == 0.85


class TestHighCollisionNamesCorroboration:
    """
    Tests for HIGH_COLLISION_NAMES - confidence via
    get_first_name_confidence when in FIRST_NAME_INDEX.
    """

    def test_maria_with_surname_corroboration(self):
        """'maria' + Greek surname → 0.80 confidence (via get_first_name_confidence)."""
        result = check_first_name("maria", has_greek_surname=True)
        assert result is not None
        assert result["confidence"] == 0.80
        assert result["match_type"] == "direct"  # Matched in FIRST_NAME_INDEX

    def test_maria_without_surname(self):
        """'maria' standalone → 0.55 confidence (low due to collision)."""
        result = check_first_name("maria", has_greek_surname=False)
        assert result is not None
        assert result["confidence"] == 0.55

    def test_sofia_with_corroboration(self):
        """'sofia' + Greek surname → 0.80."""
        result = check_first_name("sofia", has_greek_surname=True)
        assert result is not None
        assert result["confidence"] == 0.80

    def test_anna_with_corroboration(self):
        """'anna' + Greek surname → 0.80."""
        result = check_first_name("anna", has_greek_surname=True)
        assert result is not None
        assert result["confidence"] == 0.80

    def test_helen_with_corroboration(self):
        """'helen' + Greek surname → 0.80."""
        result = check_first_name("helen", has_greek_surname=True)
        assert result is not None
        assert result["confidence"] == 0.80

    def test_nick_without_corroboration(self):
        """'nick' standalone → 0.55 (high collision)."""
        result = check_first_name("nick", has_greek_surname=False)
        assert result is not None
        assert result["confidence"] == 0.55

    def test_george_with_corroboration(self):
        """'george' + Greek surname → 0.80."""
        result = check_first_name("george", has_greek_surname=True)
        assert result is not None
        assert result["confidence"] == 0.80

    def test_alex_standalone(self):
        """'alex' standalone → 0.55."""
        result = check_first_name("alex", has_greek_surname=False)
        assert result is not None
        assert result["confidence"] == 0.55

    def test_peter_with_corroboration(self):
        """'peter' + Greek surname → 0.80."""
        result = check_first_name("peter", has_greek_surname=True)
        assert result is not None
        assert result["confidence"] == 0.80

    def test_paul_standalone(self):
        """'paul' standalone → 0.55."""
        result = check_first_name("paul", has_greek_surname=False)
        assert result is not None
        assert result["confidence"] == 0.55

    def test_christina_with_corroboration(self):
        """'christina' + Greek surname → 0.80."""
        result = check_first_name("christina", has_greek_surname=True)
        assert result is not None
        assert result["confidence"] == 0.80

    def test_marina_standalone(self):
        """'marina' standalone → 0.55."""
        result = check_first_name("marina", has_greek_surname=False)
        assert result is not None
        assert result["confidence"] == 0.55

    def test_irene_with_corroboration(self):
        """'irene' + Greek surname → 0.80."""
        result = check_first_name("irene", has_greek_surname=True)
        assert result is not None
        assert result["confidence"] == 0.80

    def test_diana_standalone(self):
        """'diana' standalone → 0.55."""
        result = check_first_name("diana", has_greek_surname=False)
        assert result is not None
        assert result["confidence"] == 0.55

    def test_andreas_standalone(self):
        """'andreas' standalone → 0.55 (high collision)."""
        result = check_first_name("andreas", has_greek_surname=False)
        assert result is not None
        assert result["confidence"] == 0.55


class TestDiasporaConfidence:
    """
    Tests for DIASPORA_CONFIDENCE - when names are in FIRST_NAME_INDEX,
    they get default 0.85. The DIASPORA_CONFIDENCE dict is only used if
    name is NOT in FIRST_NAME_INDEX (step 7).
    """

    def test_james_in_index_gets_default(self):
        """'james' IS in FIRST_NAME_INDEX → gets default 0.85 (not in special sets)."""
        # james is in both FIRST_NAME_INDEX and DIASPORA_CONFIDENCE
        # but FIRST_NAME_INDEX is checked first, so DIASPORA values are ignored
        result = check_first_name("james")
        assert result is not None
        assert result["confidence"] == 0.85  # Default, not 0.55 from DIASPORA
        assert result["match_type"] == "direct"

    def test_jim_in_index_gets_default(self):
        """'jim' in FIRST_NAME_INDEX → 0.85."""
        result = check_first_name("jim")
        assert result is not None
        assert result["confidence"] == 0.85

    def test_jimmy_in_index_gets_default(self):
        """'jimmy' in FIRST_NAME_INDEX → 0.85."""
        result = check_first_name("jimmy")
        assert result is not None
        assert result["confidence"] == 0.85

    def test_ian_in_index_gets_default(self):
        """'ian' in FIRST_NAME_INDEX → 0.85 (not 0.65 from DIASPORA)."""
        result = check_first_name("ian")
        assert result is not None
        assert result["confidence"] == 0.85
        assert result["match_type"] == "direct"

    def test_gus_in_index_gets_default(self):
        """'gus' in FIRST_NAME_INDEX → 0.85 (not 0.60 from DIASPORA)."""
        result = check_first_name("gus")
        assert result is not None
        assert result["confidence"] == 0.85
        assert result["match_type"] == "direct"

    def test_bessie_in_index_gets_default(self):
        """'bessie' in FIRST_NAME_INDEX → 0.85 (not 0.50 from DIASPORA)."""
        result = check_first_name("bessie")
        assert result is not None
        assert result["confidence"] == 0.85
        assert result["match_type"] == "direct"


class TestPhoneticNormalization:
    """Tests for phonetic normalization matching through normalize_complete."""

    def test_yiorgos_phonetic_match(self):
        """'yiorgos' matches through phonetic normalization."""
        result = check_first_name("yiorgos")
        assert result is not None
        assert result["canonical"] == "Γεώργιος"

    def test_gewrgios_phonetic_match(self):
        """'gewrgios' matches through omega normalization."""
        result = check_first_name("gewrgios")
        assert result is not None
        assert result["canonical"] == "Γεώργιος"

    def test_kwstas_phonetic_match(self):
        """'kwstas' matches through omega normalization."""
        result = check_first_name("kwstas")
        assert result is not None
        assert result["canonical"] == "Κωνσταντίνος"

    def test_mixalis_phonetic_match(self):
        """'mixalis' matches through chi normalization."""
        result = check_first_name("mixalis")
        assert result is not None
        assert result["canonical"] == "Μιχαήλ"

    def test_xristos_phonetic_match(self):
        """'xristos' matches through chi normalization."""
        result = check_first_name("xristos")
        assert result is not None
        assert result["canonical"] == "Χρήστος"

    def test_euaggelos_phonetic_match(self):
        """'euaggelos' matches through eu→ev normalization."""
        result = check_first_name("euaggelos")
        assert result is not None
        assert result["canonical"] == "Ευάγγελος"

    def test_8anasis_phonetic_match(self):
        """'8anasis' matches through 8→th normalization."""
        result = check_first_name("8anasis")
        assert result is not None
        assert result["canonical"] == "Αθανάσιος"

    def test_ale3is_phonetic_match(self):
        """'ale3is' matches through 3→x normalization."""
        result = check_first_name("ale3is")
        assert result is not None
        assert result["canonical"] == "Αλέξης"

    def test_swfia_phonetic_match(self):
        """'swfia' matches through omega normalization."""
        result = check_first_name("swfia")
        assert result is not None
        assert result["canonical"] == "Σοφία"

    def test_ioannhs_phonetic_match(self):
        """'ioannhs' matches through normalization."""
        result = check_first_name("ioannhs")
        assert result is not None
        assert result["canonical"] == "Ιωάννης"


class TestConfidenceValuesExactMatch:
    """Tests for exact confidence values - ±0.00 tolerance (no approximations)."""

    def test_distinctive_spelling_exact_095(self):
        """
        DISTINCTIVE_GREEK_SPELLINGS produces exactly 0.95 via
        get_first_name_confidence.
        """
        result = check_first_name("giorgos")
        assert result["confidence"] == 0.95  # Exact match

    def test_regional_exclusive_exact_095(self):
        """Regional exclusive names produce exactly 0.95."""
        result = check_first_name("androulla")
        assert result["confidence"] == 0.95

    def test_regional_strong_exact_090(self):
        """Regional strong names produce exactly 0.90."""
        result = check_first_name("sifis")
        assert result["confidence"] == 0.90

    def test_regional_moderate_exact_085(self):
        """Regional moderate names produce exactly 0.85."""
        result = check_first_name("manolis")
        assert result["confidence"] == 0.85

    def test_high_collision_corroborated_exact_080(self):
        """HIGH_COLLISION + surname produces exactly 0.80."""
        result = check_first_name("maria", has_greek_surname=True)
        assert result["confidence"] == 0.80

    def test_convergent_diminutive_exact_050(self):
        """Convergent diminutives get exactly 0.50."""
        result = check_first_name(
            "takis"
        )  # NOT in FIRST_NAME_INDEX, gets convergent match
        assert result["confidence"] == 0.50

    def test_default_confidence_exact_085_female(self):
        """Default confidence for female names is exactly 0.85."""
        result = check_first_name(
            "roula"
        )  # In FIRST_NAME_INDEX but not in special sets
        assert result["confidence"] == 0.85

    def test_high_collision_standalone_exact_055(self):
        """HIGH_COLLISION standalone produces exactly 0.55."""
        result = check_first_name("maria", has_greek_surname=False)
        assert result["confidence"] == 0.55

    def test_high_collision_nick_exact_055(self):
        """'nick' without surname gets exactly 0.55."""
        result = check_first_name("nick", has_greek_surname=False)
        assert result["confidence"] == 0.55

    def test_high_collision_george_exact_080(self):
        """'george' with surname gets exactly 0.80."""
        result = check_first_name("george", has_greek_surname=True)
        assert result["confidence"] == 0.80


class TestMatchTypeClassification:
    """Tests for match_type classification - names in FIRST_NAME_INDEX get 'direct'."""

    def test_direct_match_type_for_index_entry(self):
        """Names in FIRST_NAME_INDEX get 'direct' type even if also in other sets."""
        result = check_first_name("george")
        assert result is not None
        assert result["match_type"] == "direct"  # In FIRST_NAME_INDEX

    def test_direct_match_type_for_distinctive(self):
        """Names in both FIRST_NAME_INDEX and DISTINCTIVE get 'direct' type."""
        result = check_first_name("giorgos")
        assert result["match_type"] == "direct"  # FIRST_NAME_INDEX checked first

    def test_regional_diagnostic_match_type(self):
        """REGIONAL_DIAGNOSTIC_NAMES (NOT in index) gets 'regional_diagnostic' type."""
        result = check_first_name("androulla")
        assert result["match_type"] == "regional_diagnostic"

    def test_convergent_diminutive_not_in_index(self):
        """Names only in CONVERGENT (not INDEX) get 'convergent_diminutive' type."""
        result = check_first_name("takis")  # NOT in INDEX, so gets convergent type
        assert result["match_type"] == "convergent_diminutive"

    def test_direct_for_high_collision_in_index(self):
        """Names in both FIRST_NAME_INDEX and HIGH_COLLISION get 'direct' type."""
        result = check_first_name("maria")
        assert result["match_type"] == "direct"

    def test_direct_for_diaspora_in_index(self):
        """Names in both FIRST_NAME_INDEX and DIASPORA get 'direct' type."""
        result = check_first_name("ian")  # In both
        assert result["match_type"] == "direct"

    def test_normalized_field_populated(self):
        """All matches populate 'normalized' field."""
        result = check_first_name("giorgos")
        assert "normalized" in result
        assert isinstance(result["normalized"], str)


class TestAdditionalFunctionality:
    """Tests for edge cases and additional functionality."""

    def test_no_match_returns_none(self):
        """Unrecognized name returns None."""
        result = check_first_name("unrecognized")
        assert result is None

    def test_short_token_no_match(self):
        """Single character returns None."""
        result = check_first_name("x")
        assert result is None

    def test_case_insensitive_matching(self):
        """Matching is case-insensitive."""
        result_lower = check_first_name("giorgos")
        result_upper = check_first_name("GIORGOS")
        result_mixed = check_first_name("GiOrGoS")
        assert result_lower is not None
        assert result_upper is not None
        assert result_mixed is not None
        assert result_lower["canonical"] == result_upper["canonical"]
        assert result_lower["canonical"] == result_mixed["canonical"]

    def test_layer_field_populated(self):
        """All matches include 'layer': 'first_name'."""
        result = check_first_name("giorgos")
        assert result["layer"] == "first_name"

    def test_token_preserved_in_result(self):
        """Original token is preserved in result."""
        result = check_first_name("GiOrGoS")
        assert result["token"] == "GiOrGoS"  # Original case preserved
