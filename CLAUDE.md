# VIP Engine

Greek username detection system for filtering Instagram followers. Processes usernames (Latin script) through three detection layers: surname suffixes, first names, semantic prefixes.

## Repository

- **GitHub:** https://github.com/chrimar3/odyssey.git
- **Status:** 387 tests passing, all pre-commit hooks configured
- **Python:** 3.9+

## Source of Truth

See @docs/CLAUDE_CODE_BOOTSTRAP_v2.md for complete specifications.
See @agent_docs/confidence_matrix.md for confidence values.
See @agent_docs/test_requirements.md for test specifications.

## Architecture

```
vip_engine/
├── models.py           # DetectionResult, Evidence, Layer
├── config.py           # Constants (±0.00 tolerance)
├── normalizer.py       # 10-step phonetic pipeline
├── layer1_surname.py   # Suffix detection
├── layer2_firstname.py # Name matching
├── layer3_prefix.py    # Semantic prefixes
├── aggregator.py       # Multi-signal combination
├── unicode_prefilter.py
└── data/               # Pattern data files
```

## Setup

```bash
git clone https://github.com/chrimar3/odyssey.git
cd odyssey
pip install -e ".[dev]"             # Install with dev dependencies
pre-commit install                  # Install git hooks
```

## Commands

```bash
pytest tests/ -v                    # All tests (387 tests)
pytest tests/unit/test_<module>.py  # Single module
python -m mypy vip_engine/          # Type check
pre-commit run --all-files          # Run all hooks (black, isort, flake8, mypy, air-gap)
```

## Critical Constraints

CONFIDENCE VALUES: ±0.00 tolerance. If spec says 0.95, code produces exactly 0.95.
AIR-GAP: Zero network imports. No requests, urllib, httpx, aiohttp, socket.
PATTERN ORDER: Longest-first, `-ou` last. Do not reorder.

## WHY These Constraints

- Confidence tolerance: Domain experts validated exact values through linguistic research
- Air-gap: Protects official Instagram account during processing phases
- Pattern order: Prevents false matches on shorter suffixes

## How to Verify Work

1. Run tests for current module
2. Check no forbidden imports: `grep -rn "import requests" vip_engine/`
3. Verify confidence values match spec exactly
4. Type check passes

## Task Sequence

Follow dependency chain in bootstrap §3. Do not skip ahead.

```
VE-001 → VE-002/003 → VE-004 → VE-005/006 → VE-007/008 → 
VE-009/010 → VE-011 → VE-012 → VE-013 → VE-014/015/016
```

Use `/project:vip-task VE-XXX` to execute tasks with proper workflow.
