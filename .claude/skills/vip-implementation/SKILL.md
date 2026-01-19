# VIP Engine Implementation Skill

Domain skill for implementing the Greek username detection system.

## Overview

This skill provides knowledge for implementing VIP Engine modules according to the bootstrap specification.

## Detection Pipeline

```
Username → Stage 0 (Tokenize) → Unicode Pre-filter
                                      ↓
         ┌────────────────────────────┼────────────────────────────┐
         ↓                            ↓                            ↓
    Layer 1                      Layer 2                      Layer 3
  Surname Suffix              First Name                  Semantic Prefix
         ↓                            ↓                            ↓
         └────────────────────────────┼────────────────────────────┘
                                      ↓
                                 Aggregator
                                      ↓
                              DetectionResult
```

## Key Confidence Values (±0.00)

### Surname Suffixes
- `-opoulos`: 0.95
- `-akis`: 0.90
- `-oglou`: 0.92
- `-idis`: 0.88
- `-ou` (base): 0.50

### Cypriot -ou Boost
- Exclusive stems: 0.90
- Strong stems: 0.75
- Weak stems: 0.60

### First Names
- Distinctive Greek spellings: 0.95
- HIGH_COLLISION + corroboration: 0.80
- HIGH_COLLISION standalone: 0.55

### Aggregation
- Two signals: max + 0.05
- Three+ signals: max + 0.10
- Cap: 0.99

## Normalization Pipeline (10 Steps)

1. Informal keyboard mappings (8→th, 3→x, 4→ps)
2. Classical spellings (ph→f, rh→r, ks→x)
3. αυ/ευ normalization (af→av, ef→ev)
4. Chi standardization (ch→x, kh→x)
5. Gamma palatalization (gi+vowel→yi+vowel)
6. μπ/ντ/γκ normalization (initial position)
7. Iotacism convergence (ei→i, oi→i)
8. Omega normalization (w→o)
9. Degemination (double consonants→single)

**ORDER IS CRITICAL** - Do not reorder steps.

## Implementation Checklist

For each module:
1. Read specification from bootstrap doc
2. Implement exactly as specified
3. Add type hints to all functions
4. Add docstrings to public functions
5. Verify no forbidden imports
6. Write tests to specification count
7. Run mypy type check
8. Run pytest

## Common Patterns

### Confidence Assignment
```python
# Always use exact values from spec
confidence = 0.95  # Not 0.94 or 0.96

# Never calculate when spec provides value
# WRONG: confidence = base * modifier
# RIGHT: confidence = 0.95  # per spec
```

### Layer Result Structure
```python
return {
    'token': token,
    'confidence': 0.95,  # exact from spec
    'layer': 'surname_suffix',
    # ... other fields per spec
}
```
