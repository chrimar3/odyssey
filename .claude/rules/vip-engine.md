# VIP Engine Rules

**Applies to:** `vip_engine/**`

## Constitution Article III: VIP Engine Integrity

These rules are IMMUTABLE and apply to all code in `vip_engine/`.

### 1. Confidence Score Tolerance
- All confidence values MUST match specification with ±0.00 tolerance
- If spec says 0.95, code produces exactly 0.95
- Never use `pytest.approx()` for confidence assertions
- Never use `>` or `<` comparisons where `==` is specified

### 2. Air-Gap Protocol (Article I)
FORBIDDEN imports in vip_engine/:
```python
# NEVER import these
import requests      # FORBIDDEN
import urllib        # FORBIDDEN
import httpx         # FORBIDDEN
import aiohttp       # FORBIDDEN
import socket        # FORBIDDEN
```

### 3. Pattern Ordering
- Suffix patterns: longest-first
- `-ou` suffix: MUST be last
- Do not reorder patterns without domain expert approval

### 4. Normalization Pipeline
- 10-step order-dependent pipeline
- Steps MUST execute in exact order specified in §7
- Do not reorder, skip, or combine steps

### 5. Source of Truth
For any conflict, priority order:
1. Constitution Articles I-III (immutable)
2. CLAUDE_CODE_BOOTSTRAP_v2.md (consolidated truth)
3. agent_docs/confidence_matrix.md (quick reference)

### 6. Implementation Standards
- Type hints required on all functions
- Docstrings required on all public functions
- No modifications without domain expert re-validation
- All 345 test cases must pass before production
