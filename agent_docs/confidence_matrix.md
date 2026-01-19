# Confidence Score Matrix

**Source:** CLAUDE_CODE_BOOTSTRAP_v2.md §14
**Tolerance:** ±0.00 (exact match required)

## Layer 1: Surname Suffixes

| Pattern | Confidence | Region |
|---------|------------|--------|
| `-opoulos` | 0.95 | Peloponnese |
| `-akis` | 0.90 | Crete/Cyclades |
| `-iadis` | 0.90 | Pontus/N.Greece |
| `-oglou` | 0.92 | Asia Minor |
| `-idis` | 0.88 | Pontus/N.Greece |
| `-atos` | 0.88 | Ionian Islands |
| `-akos` | 0.88 | Mani (Laconia) |
| `-eas` | 0.88 | Mani (Messinia) |
| `-ousis` | 0.88 | Chios |
| `-oullis/-oulla` | 0.85 | Cyprus |
| `-oulis` | 0.85 | Thessaly |
| `-ellis` | 0.85 | Lesbos/Dodecanese |
| `-allis` | 0.85 | Dodecanese |
| `-oudis` | 0.85 | Thrace/Macedonia |
| `-tzis` | 0.80 | Occupational |
| `-ou` (base) | 0.50 | Cyprus genitive |

## Layer 1: Cypriot -ou Boost

| Stem Tier | Boosted Confidence |
|-----------|-------------------|
| Exclusive (loizou, kyprianou, paphiti) | 0.90 |
| Strong (savva, louca, etc.) | 0.75 |
| Weak (georgi, nicola, etc.) | 0.60 |
| Partial (4+ char match) | 0.55 |
| Unknown | 0.50 |

## Layer 2: First Names

| Match Type | Confidence |
|------------|------------|
| DISTINCTIVE_GREEK_SPELLINGS | 0.95 |
| Direct equivalence match | 0.95 |
| Regional exclusive (Manousos, Androulla) | 0.95 |
| Regional strong (Tsambikos, Gerasimos) | 0.90-0.95 |
| Phonetic normalized match | 0.85 |
| HIGH_COLLISION + surname corroboration | 0.80 |
| Anglicized standard | 0.75 |
| Regional moderate (Spyridon→Corfu) | 0.70 |
| Anglicized UK diaspora (Ian) | 0.65 |
| HIGH_COLLISION standalone | 0.55 |
| Anglicized US diaspora (James, Gus) | 0.55-0.60 |
| Anglicized outdated (Bessie) | 0.50 |
| Convergent diminutive | 0.45-0.55 |

## Layer 3: Aggregation

| Scenario | Confidence |
|----------|------------|
| Single signal | Base confidence |
| Two signals | max + 0.05 |
| Three+ signals | max + 0.10 |
| Maximum cap | 0.99 |

## System Constants

| Constant | Value |
|----------|-------|
| GREEK_DETECTION_THRESHOLD | 0.50 |
| PRODUCTION_THRESHOLD | 0.60 |
| CONFIDENCE_CAP | 0.99 |
| MULTI_SIGNAL_BOOST | 0.05 |
