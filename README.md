# Odyssey

[![Tests](https://img.shields.io/badge/tests-387%20passing-brightgreen)]()
[![Python](https://img.shields.io/badge/python-3.9%2B-blue)]()

Greek username detection system for filtering Instagram followers for Athens event targeting.

**Repository:** https://github.com/chrimar3/odyssey.git

## Overview

Odyssey processes Instagram usernames (Latin script only) to identify potential Greek VIPs through:

- **Layer 1**: Surname suffix detection with regional attribution
- **Layer 2**: First name equivalence matching with phonetic normalization
- **Layer 3**: Semantic prefix detection (saint names, occupational)

## Installation

```bash
pip install -e ".[dev]"
```

## Usage

```python
from vip_engine import detect_greek, PRODUCTION_THRESHOLD

result = detect_greek("papadopoulos_adventures")

print(f"Is Greek: {result.is_greek}")
print(f"Confidence: {result.confidence}")
print(f"Meets threshold: {result.meets_production_threshold}")
print(f"Evidence: {result.evidence_summary()}")
```

## Development

```bash
# Install with dev dependencies
pip install -e ".[dev]"
pre-commit install

# Run tests
pytest tests/ -v

# Type check
python -m mypy vip_engine/

# Run all pre-commit hooks
pre-commit run --all-files
```

## Architecture

See `docs/CLAUDE_CODE_BOOTSTRAP_v2.md` for complete specifications.

## Constraints

- **Air-Gap Protocol**: Zero network dependencies (Constitution Article I)
- **Confidence Tolerance**: ±0.00 on all values (Constitution Article III)
- **387 Test Cases**: All passing (unit, integration, regression, performance)
