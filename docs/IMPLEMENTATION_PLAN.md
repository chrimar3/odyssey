# VIP Engine Implementation Plan

## Overview

Implement the Greek username detection system (15 tasks, 345 tests) following the bootstrap specification with strict constraints: ±0.00 confidence tolerance, air-gap protocol, pattern ordering.

**Current State:** VE-001 complete (project structure). All modules are empty placeholders.

---

## Phase 1: Foundation

| Task | File | Tests | Parallel |
|------|------|-------|----------|
| VE-002 | `vip_engine/models.py` | 5 | Yes |
| VE-003 | `vip_engine/config.py` | 0 | Yes |

**Actions:**
1. Implement `models.py` - Layer enum, Evidence dataclass, DetectionResult dataclass
2. Implement `config.py` - All constants (PRODUCTION_THRESHOLD=0.60, etc.)
3. Write `tests/unit/test_models.py` (5 tests)

**Verification:**
```bash
pytest tests/unit/test_models.py -v
python -c "from vip_engine.config import PRODUCTION_THRESHOLD; assert PRODUCTION_THRESHOLD == 0.60"
```

---

## Phase 2: Normalization (HIGH RISK)

| Task | File | Tests |
|------|------|-------|
| VE-004 | `vip_engine/normalizer.py` | 60 |

**Actions:**
1. Implement `normalize_username()` - Stage 0 tokenizer
2. Implement `normalize_complete()` - 10-step pipeline (ORDER CRITICAL)
3. Write `tests/unit/test_normalizer.py` (60 tests)

**Critical v3.2 Fixes:**
- Step 2: `ks` → `x` (aleksis → alexis)
- Step 5: Gamma palatalization without double-yi (yiannis → yianis)

**Verification:**
```bash
pytest tests/unit/test_normalizer.py -v
python -c "from vip_engine.normalizer import normalize_complete; assert normalize_complete('aleksis') == 'alexis'"
python -c "from vip_engine.normalizer import normalize_complete; assert normalize_complete('yiannis') == 'yianis'"
```

---

## Phase 3: Detection Layers

### Group A - Data Files (Parallel)

| Task | File | Tests |
|------|------|-------|
| VE-005 | `vip_engine/data/surname_patterns.py` | 0 |
| VE-007 | `vip_engine/data/firstname_index.py` | 0 |
| VE-009 | `vip_engine/data/prefix_patterns.py` | 0 |
| VE-011 | `vip_engine/unicode_prefilter.py` | 0 |

**Critical:** SUFFIX_PATTERNS must be longest-first, `-ou` LAST.

### Group B - Layer Implementations (Parallel, after Group A)

| Task | File | Tests |
|------|------|-------|
| VE-006 | `vip_engine/layer1_surname.py` | 65 |
| VE-008 | `vip_engine/layer2_firstname.py` | 100 |
| VE-010 | `vip_engine/layer3_prefix.py` | 20 |

**Actions:**
1. Implement each layer following spec exactly
2. Write tests in `tests/unit/test_layer1.py`, `test_layer2.py`, `test_layer3.py`

**Verification:**
```bash
pytest tests/unit/test_layer1.py tests/unit/test_layer2.py tests/unit/test_layer3.py -v
```

---

## Phase 4: Integration

| Task | File | Tests |
|------|------|-------|
| VE-012 | `vip_engine/aggregator.py` | 25 |
| VE-013 | `vip_engine/__init__.py` | 0 |

**Actions:**
1. Implement `aggregator.py` - multi-signal boosting (max + 0.05/0.10, cap 0.99)
2. Implement `detect_greek()` in `__init__.py` - wire up full pipeline
3. Write `tests/unit/test_aggregator.py` (25 tests)

**Verification:**
```bash
pytest tests/unit/test_aggregator.py -v
python -c "from vip_engine import detect_greek; r = detect_greek('nikos_papadopoulos'); assert r.is_greek and r.confidence >= 0.95"
```

---

## Phase 5: Validation (Parallel)

| Task | Location | Tests |
|------|----------|-------|
| VE-014 | `tests/integration/` | 75 |
| VE-015 | `tests/regression/test_v32_fixes.py` | 6 |
| VE-016 | `tests/performance/` | 9 |

**Critical Regression Tests (VE-015):**
```python
assert normalize_complete("aleksis") == "alexis"
assert normalize_complete("yiannis") == "yianis"
assert "yiia" not in normalize_complete("kaloyiannis")
assert detect_greek("androulla_adventures").confidence >= 0.85
assert PRODUCTION_THRESHOLD == 0.60
```

---

## Critical Files

| File | Purpose |
|------|---------|
| `docs/CLAUDE_CODE_BOOTSTRAP_v2.md` | Complete specification (§4-§13 have exact code) |
| `agent_docs/confidence_matrix.md` | Quick reference for confidence values |
| `agent_docs/test_requirements.md` | Test counts per module |

---

## Constraints (Constitution)

1. **Air-Gap:** No imports of `requests`, `urllib`, `httpx`, `aiohttp`, `socket`
2. **Confidence:** ±0.00 tolerance - use exact values from spec
3. **Pattern Order:** Longest-first, `-ou` last
4. **Normalization:** 10 steps in exact order, no reordering

---

## Final Verification

```bash
# All 345 tests
pytest tests/ -v

# Type check
python -m mypy vip_engine/ --strict

# Air-gap check
grep -rn "import requests\|import urllib\|import httpx\|import aiohttp\|import socket" vip_engine/

# Smoke test
python -c "from vip_engine import detect_greek, PRODUCTION_THRESHOLD; print('OK')"
```

---

## Test Summary

| Category | Count |
|----------|-------|
| Unit: models | 5 |
| Unit: normalizer | 60 |
| Unit: layer1 | 65 |
| Unit: layer2 | 100 |
| Unit: layer3 | 20 |
| Unit: aggregator | 25 |
| Integration | 75 |
| Regression | 6 |
| Performance | 9 |
| **TOTAL** | **345** |
