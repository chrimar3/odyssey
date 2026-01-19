# Test Rules

**Applies to:** `tests/**`

## Test Requirements

Total required: **345 test cases**

| Category | Count | Location |
|----------|-------|----------|
| Unit: Normalizer | 60 | tests/unit/test_normalizer.py |
| Unit: Layer 1 | 65 | tests/unit/test_layer1.py |
| Unit: Layer 2 | 100 | tests/unit/test_layer2.py |
| Unit: Layer 3 | 20 | tests/unit/test_layer3.py |
| Unit: Aggregator | 25 | tests/unit/test_aggregator.py |
| Integration | 75 | tests/integration/ |
| Regression | 6 | tests/regression/test_v32_fixes.py |
| Performance | 9 | tests/performance/ |

## Test Principles

### 1. Exact Confidence Values
```python
# CORRECT - exact match
assert result.confidence == 0.95

# WRONG - never use approx for confidence
assert result.confidence == pytest.approx(0.95)

# WRONG - never use inequality
assert result.confidence >= 0.95
```

### 2. Air-Gap Verification
Include in test suite:
```python
def test_no_forbidden_imports():
    """Verify vip_engine has no network dependencies."""
    forbidden = ['requests', 'urllib', 'httpx', 'aiohttp', 'socket']
    # grep vip_engine/ for forbidden imports
```

### 3. Critical Regression Tests (v3.2)
These MUST pass:
```python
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

### 4. Test Independence
- Tests should not depend on each other
- Each test should set up its own state
- No shared mutable state between tests

### 5. Test Naming
- File: `test_<module>.py`
- Function: `test_<what>_<condition>_<expected>`
- Example: `test_surname_suffix_opoulos_returns_095`
