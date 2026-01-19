# Test Requirements

**Source:** CLAUDE_CODE_BOOTSTRAP_v2.md §15
**Total Required:** 345 test cases

## Test Distribution

| Category | Count | Location |
|----------|-------|----------|
| Unit: Normalizer | 60 | `tests/unit/test_normalizer.py` |
| Unit: Layer 1 | 65 | `tests/unit/test_layer1.py` |
| Unit: Layer 2 | 100 | `tests/unit/test_layer2.py` |
| Unit: Layer 3 | 20 | `tests/unit/test_layer3.py` |
| Unit: Aggregator | 25 | `tests/unit/test_aggregator.py` |
| Integration | 75 | `tests/integration/` |
| Regression | 6 | `tests/regression/test_v32_fixes.py` |
| Performance | 9 | `tests/performance/` |

## Critical Regression Tests (MUST PASS)

These tests verify v3.2 fixes and are non-negotiable:

```python
# All must pass - v3.2 fixes
def test_ks_to_x(): 
    assert normalize_complete("aleksis") == "alexis"

def test_gamma_no_double(): 
    assert normalize_complete("yiannis") == "yianis"

def test_gamma_medial(): 
    assert "yiia" not in normalize_complete("kaloyiannis")

def test_androulla(): 
    assert detect_greek("androulla_adventures").confidence >= 0.85

def test_threshold(): 
    assert PRODUCTION_THRESHOLD == 0.60
```

## Test per Task

| Task | Test Count | Test File |
|------|------------|-----------|
| VE-002 | 5 | tests/unit/test_models.py |
| VE-004 | 60 | tests/unit/test_normalizer.py |
| VE-006 | 65 | tests/unit/test_layer1.py |
| VE-008 | 100 | tests/unit/test_layer2.py |
| VE-010 | 20 | tests/unit/test_layer3.py |
| VE-012 | 25 | tests/unit/test_aggregator.py |
| VE-014 | 75 | tests/integration/ |
| VE-015 | 6 | tests/regression/test_v32_fixes.py |
| VE-016 | 9 | tests/performance/ |

## Test Principles

1. **Exact Confidence Values**: Assert `==`, never `>` or `pytest.approx()`
2. **Air-Gap Verification**: Test that forbidden imports are absent
3. **Pattern Order**: Verify longest-first, `-ou` last
4. **Type Safety**: Use mypy strict mode
5. **Independence**: Tests should not depend on each other
