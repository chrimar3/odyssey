# VIP Task Workflow Command

Execute a VIP Engine task from the checklist.

## Usage
```
/project:vip-task VE-XXX
```

## Workflow

1. **Identify Task**: Look up VE-XXX in docs/CLAUDE_CODE_BOOTSTRAP_v2.md §3
2. **Check Dependencies**: Verify all dependency tasks are complete
3. **Read Specification**: Load the relevant section from bootstrap doc
4. **Implement**: Write code exactly as specified (±0.00 tolerance)
5. **Verify Air-Gap**: Confirm no forbidden imports
6. **Run Tests**: Execute tests for this module
7. **Type Check**: Run `python -m mypy vip_engine/`

## Task Checklist Reference

| Task | Description | Dependencies | Tests | Source |
|------|-------------|--------------|-------|--------|
| VE-001 | Project structure | — | — | §1 |
| VE-002 | models.py | VE-001 | 5 | §4 |
| VE-003 | config.py | VE-001 | — | §5 |
| VE-004 | normalizer.py | VE-003 | 60 | §7 |
| VE-005 | data/surname_patterns.py | VE-003 | — | §6.1 |
| VE-006 | layer1_surname.py | VE-004, VE-005 | 65 | §8 |
| VE-007 | data/firstname_index.py | VE-003 | — | §6.2 |
| VE-008 | layer2_firstname.py | VE-004, VE-007 | 100 | §9 |
| VE-009 | data/prefix_patterns.py | VE-003 | — | §6.3 |
| VE-010 | layer3_prefix.py | VE-004, VE-009 | 20 | §10 |
| VE-011 | unicode_prefilter.py | VE-003 | — | §11 |
| VE-012 | aggregator.py | VE-006, VE-008, VE-010, VE-011 | 25 | §12 |
| VE-013 | Public API __init__.py | VE-012 | — | §13 |
| VE-014 | Integration tests | VE-013 | 75 | §15 |
| VE-015 | Regression tests | VE-013 | 6 | §15 |
| VE-016 | Performance tests | VE-013 | 9 | §15 |

## Verification Checklist

Before marking task complete:
- [ ] Code matches bootstrap specification exactly
- [ ] No network imports (requests, urllib, httpx, aiohttp, socket)
- [ ] Confidence values have ±0.00 tolerance
- [ ] Type hints present on all functions
- [ ] Docstrings present
- [ ] Tests pass: `pytest tests/unit/test_<module>.py -v`
- [ ] Type check passes: `python -m mypy vip_engine/<module>.py`
