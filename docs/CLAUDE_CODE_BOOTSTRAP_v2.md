# VIP Engine Bootstrap Document
**Target:** Claude Code Execution | **Version:** 2.0 | **Date:** 18 January 2026

> **Consolidated Document**: This document merges `CLAUDE_CODE_BOOTSTRAP.md` v1.0 and `CLAUDE_CODE_BOOTSTRAP_PATCH_v1.md` into a single self-contained handoff document for implementation.

---

## Table of Contents

1. [Quick Start](#1-quick-start)
2. [Constitution Extract (IMMUTABLE)](#2-constitution-extract-immutable)
3. [Task Checklist](#3-task-checklist)
4. [Models](#4-models)
5. [Configuration Constants](#5-configuration-constants)
6. [Data Structures](#6-data-structures)
7. [Normalization Pipeline](#7-normalization-pipeline)
8. [Layer 1: Surname Detection](#8-layer-1-surname-detection)
9. [Layer 2: First Name Detection](#9-layer-2-first-name-detection)
10. [Layer 3: Semantic Prefix Detection](#10-layer-3-semantic-prefix-detection)
11. [Unicode Pre-filter](#11-unicode-pre-filter)
12. [Aggregator](#12-aggregator)
13. [Public API](#13-public-api)
14. [Confidence Score Matrix](#14-confidence-score-matrix)
15. [Test Requirements](#15-test-requirements)
16. [Source of Truth Declaration](#16-source-of-truth-declaration)

---

## 1. Quick Start

### Project Structure
```
odyssey/
â”œâ”€â”€ vip_engine/
â”‚   â”œâ”€â”€ __init__.py
â”‚   â”œâ”€â”€ config.py
â”‚   â”œâ”€â”€ models.py
â”‚   â”œâ”€â”€ normalizer.py
â”‚   â”œâ”€â”€ layer1_surname.py
â”‚   â”œâ”€â”€ layer2_firstname.py
â”‚   â”œâ”€â”€ layer3_prefix.py
â”‚   â”œâ”€â”€ aggregator.py
â”‚   â”œâ”€â”€ unicode_prefilter.py
â”‚   â””â”€â”€ data/
â”‚       â”œâ”€â”€ surname_patterns.py
â”‚       â”œâ”€â”€ firstname_index.py
â”‚       â””â”€â”€ prefix_patterns.py
â”œâ”€â”€ tests/
â”‚   â”œâ”€â”€ unit/
â”‚   â”œâ”€â”€ integration/
â”‚   â”œâ”€â”€ regression/
â”‚   â””â”€â”€ performance/
â””â”€â”€ pyproject.toml
```

### First 3 Tasks
1. **VE-001**: Create project structure, `pyproject.toml`
2. **VE-002**: Implement `models.py` (dataclasses) â€” see Â§4
3. **VE-003**: Implement `config.py` (all constants) â€” see Â§5

---

## 2. Constitution Extract (IMMUTABLE)

### Article I: Air-Gap Protocol
1. Phase A code SHALL NEVER import network libraries (`requests`, `urllib`, `httpx`, `aiohttp`, `socket`)
2. Phase A code SHALL NEVER make any network calls, DNS lookups, or external connections
3. Phase A operates EXCLUSIVELY on local filesystem
4. Phase A and Phase B MUST be separate scripts with no shared runtime
5. Data transfer between phases MUST be manual (human copies file)
6. VIP Engine module SHALL have ZERO network dependencies

### Article II: Account Safety
1. Official Sadhguru account credentials SHALL NEVER appear in codebase
2. Official Sadhguru account credentials SHALL NEVER appear in environment variables
3. Official Sadhguru account credentials SHALL NEVER appear in configuration files
4. Only designated burner accounts permitted for Phase B operations
5. Burner credentials loaded EXCLUSIVELY from environment variables
6. All Instagram API calls MUST route through proxy rotation

### Article III: VIP Engine Integrity
1. VIP Engine SHALL implement Layer 1-3 specifications EXACTLY as documented
2. Confidence scores SHALL match specification values with ZERO tolerance (Â±0.00)
3. Pattern ordering SHALL follow specification (longest-first, `-ou` last)
4. Phonetic normalization SHALL follow the 10-step order-dependent pipeline
5. No modifications to detection logic without domain expert re-validation
6. All 345 test cases from test strategy SHALL pass before production use

---

## 3. Task Checklist

| Task | Description | Dependencies | Tests | Source |
|------|-------------|--------------|-------|--------|
| VE-001 | Project structure, pyproject.toml | â€” | â€” | Â§1 |
| VE-002 | `models.py` (dataclasses) | VE-001 | 5 | Â§4 |
| VE-003 | `config.py` (constants) | VE-001 | â€” | Â§5 |
| VE-004 | `normalizer.py` | VE-003 | 60 | Â§7 |
| VE-005 | `data/surname_patterns.py` | VE-003 | â€” | Â§6.1 |
| VE-006 | `layer1_surname.py` | VE-004, VE-005 | 65 | Â§8 |
| VE-007 | `data/firstname_index.py` | VE-003 | â€” | Â§6.2 |
| VE-008 | `layer2_firstname.py` | VE-004, VE-007 | 100 | Â§9 |
| VE-009 | `data/prefix_patterns.py` | VE-003 | â€” | Â§6.3 |
| VE-010 | `layer3_prefix.py` | VE-004, VE-009 | 20 | Â§10 |
| VE-011 | `unicode_prefilter.py` | VE-003 | â€” | Â§11 |
| VE-012 | `aggregator.py` | VE-006, VE-008, VE-010, VE-011 | 25 | Â§12 |
| VE-013 | Public API `__init__.py` | VE-012 | â€” | Â§13 |
| VE-014 | Integration tests | VE-013 | 75 | Â§15 |
| VE-015 | Regression tests | VE-013 | 6 | Â§15 |
| VE-016 | Performance tests | VE-013 | 9 | Â§15 |

---

## 4. Models

**File:** `vip_engine/models.py`

```python
"""
VIP Engine data models.
Per Constitution Article III: These definitions are authoritative.
"""

from dataclasses import dataclass, field
from typing import Optional, List, Dict
from enum import Enum


class Layer(Enum):
    """Detection layer identifiers."""
    UNICODE_PREFILTER = "unicode_prefilter"
    SURNAME_SUFFIX = "surname_suffix"
    FIRST_NAME = "first_name"
    SEMANTIC_PREFIX = "semantic_prefix"


@dataclass
class Evidence:
    """Single detection signal from one layer."""
    layer: Layer
    match: str                      # What was matched (e.g., "-opoulos", "Î“Î¹ÏŽÏÎ³Î¿Ï‚")
    confidence: float               # Layer-specific confidence
    details: Dict = field(default_factory=dict)  # Layer-specific metadata


@dataclass
class DetectionResult:
    """Complete detection output for one username."""
    username: str
    is_greek: bool                  # confidence >= GREEK_DETECTION_THRESHOLD
    confidence: float               # 0.00 - 0.99
    meets_production_threshold: bool  # confidence >= PRODUCTION_THRESHOLD
    is_cypriot: bool                # MVP: False (deferred)
    regional_origin: Optional[Dict[str, str]]  # MVP: None (deferred)
    evidence: List[Evidence] = field(default_factory=list)
    
    def evidence_summary(self) -> str:
        """Human-readable evidence string for CSV output."""
        parts = [f"{e.layer.value}:{e.match}({e.confidence:.2f})" for e in self.evidence]
        return "; ".join(parts)
```

---

## 5. Configuration Constants

**File:** `vip_engine/config.py`

```python
"""
VIP Engine configuration constants.
Per Constitution Article III: Â±0.00 tolerance on all confidence values.
"""

# Thresholds
GREEK_DETECTION_THRESHOLD = 0.50
PRODUCTION_THRESHOLD = 0.60
CONFIDENCE_CAP = 0.99
MULTI_SIGNAL_BOOST = 0.05

# Layer Weights
LAYER_WEIGHTS = {
    'surname_suffix': 1.0,
    'first_name': 0.9,
    'semantic_prefix': 0.7,
}

# Stem Length
MIN_STEM_LENGTH_DEFAULT = 2
MIN_STEM_LENGTH_HIGH_RISK = 3  # -ellis, -allis, -eas, -ou

# Cypriot Boost Values (Â±0.00 tolerance)
CYPRIOT_BOOST_VALUES = {
    'exclusive': 0.90,
    'strong': 0.75,
    'weak': 0.60,
    'partial': 0.55,
    'unknown': 0.50,
}

# Unicode Detection
GREEK_UNICODE_RANGES = [(0x0370, 0x03FF), (0x1F00, 0x1FFF)]
UNICODE_AUTO_PASS_CONSECUTIVE = 3
UNICODE_PARTIAL_BOOST = 0.40
UNICODE_HEAVY_BOOST = 0.70
```

---

## 6. Data Structures

### 6.1 Suffix Patterns

**File:** `vip_engine/data/surname_patterns.py`

```python
"""
Greek surname suffix patterns.
CRITICAL: Order is longest-first, -ou MUST be last.
"""

SUFFIX_PATTERNS = [
    # LENGTH 7+
    (r'opoul(os|ou|oylos|oulos|o)$', '-opoulos', 'Peloponnese', 0.95),
    # LENGTH 6
    (r'oull(is|i|a|ou|hs)$', '-oullis/-oulla', 'Cyprus', 0.85),
    # LENGTH 5
    (r'i?ad(is|es|ou|hs)$', '-iadis', 'Pontus/N.Greece', 0.90),
    (r'ogl(ou|u|oy|hlu)$', '-oglou', 'Asia Minor', 0.92),
    (r'oul(is|i|hs)$', '-oulis', 'Thessaly', 0.85),
    (r'oud(is|as|a|hs)$', '-oudis', 'Thrace/Macedonia', 0.85),
    (r'ous(is|i|sis)$', '-ousis', 'Chios', 0.88),
    (r'ell(is|i)$', '-ellis', 'Lesbos/Dodecanese', 0.85),
    (r'all(is|i)$', '-allis', 'Dodecanese', 0.85),
    # LENGTH 4
    (r'id(is|es|ou|hs|eis|ydis|edis)$', '-idis', 'Pontus/N.Greece', 0.88),
    (r'ak(is|i|hs)$', '-akis', 'Crete/Cyclades', 0.90),
    (r'ak(os|ou)$', '-akos', 'Mani (Laconia)', 0.88),
    (r'at(os|ou)$', '-atos', 'Ionian Islands', 0.88),
    (r'tz(is|es|hs|i|djis)$', '-tzis', 'Occupational', 0.80),
    # LENGTH 3
    (r'e(as|a)$', '-eas', 'Mani (Messinia)', 0.88),
    # LENGTH 2 - MUST BE LAST
    (r'ou$', '-ou', 'Cyprus/Feminine', 0.50),
]

CYPRIOT_EXCLUSIVE_STEMS = {'loizou', 'kyprianou', 'paphiti'}

CYPRIOT_STRONG_STEMS = {
    'savva', 'louca', 'neophyt', 'kypria', 'prodrom',
    'clerid', 'polycarp', 'chrysostom'
}

CYPRIOT_WEAK_STEMS = {
    'georgi', 'ioann', 'christ', 'constant', 'nicola', 'dimitri',
    'mihail', 'andrea', 'petro', 'pavlo', 'panagi', 'evangel',
    'theodo', 'anastas', 'vasili', 'stavro', 'sotiri', 'antoni',
    'gregori', 'nikola', 'alexand', 'charalamb', 'stylia', 'kyriac',
    'yiorgi', 'giorgi', 'christo', 'marko', 'lambro', 'eleftheri',
    'nichola', 'costant', 'michail', 'demetr', 'yianni'
}

ENGLISH_FALSE_POSITIVES = {
    '-ellis': {'ellis', 'nellis', 'willis'},
    '-allis': {'wallis', 'tallis', 'callis'},
}
```

### 6.2 First Name Index

**File:** `vip_engine/data/firstname_index.py`

```python
"""
Greek first name equivalence classes.
Maps Greeklish variants â†’ Greek canonical form.
"""

FIRST_NAME_INDEX = {
    # Georgios
    'georgios': 'Î“ÎµÏŽÏÎ³Î¹Î¿Ï‚', 'gewrgios': 'Î“ÎµÏŽÏÎ³Î¹Î¿Ï‚', 'giorgos': 'Î“ÎµÏŽÏÎ³Î¹Î¿Ï‚',
    'yiorgos': 'Î“ÎµÏŽÏÎ³Î¹Î¿Ï‚', 'yorgos': 'Î“ÎµÏŽÏÎ³Î¹Î¿Ï‚', 'yorgo': 'Î“ÎµÏŽÏÎ³Î¹Î¿Ï‚',
    'jorgos': 'Î“ÎµÏŽÏÎ³Î¹Î¿Ï‚', 'giwrgos': 'Î“ÎµÏŽÏÎ³Î¹Î¿Ï‚', 'giorgakis': 'Î“ÎµÏŽÏÎ³Î¹Î¿Ï‚',
    'yorgaki': 'Î“ÎµÏŽÏÎ³Î¹Î¿Ï‚', 'gwgw': 'Î“ÎµÏŽÏÎ³Î¹Î¿Ï‚', 'george': 'Î“ÎµÏŽÏÎ³Î¹Î¿Ï‚',
    'jorge': 'Î“ÎµÏŽÏÎ³Î¹Î¿Ï‚', 'georgie': 'Î“ÎµÏŽÏÎ³Î¹Î¿Ï‚',
    # Ioannis
    'ioannis': 'Î™Ï‰Î¬Î½Î½Î·Ï‚', 'ioanis': 'Î™Ï‰Î¬Î½Î½Î·Ï‚', 'ioannhs': 'Î™Ï‰Î¬Î½Î½Î·Ï‚',
    'iwannhs': 'Î™Ï‰Î¬Î½Î½Î·Ï‚', 'giannis': 'Î™Ï‰Î¬Î½Î½Î·Ï‚', 'yannis': 'Î™Ï‰Î¬Î½Î½Î·Ï‚',
    'yiannis': 'Î™Ï‰Î¬Î½Î½Î·Ï‚', 'yanis': 'Î™Ï‰Î¬Î½Î½Î·Ï‚', 'jani': 'Î™Ï‰Î¬Î½Î½Î·Ï‚',
    'janis': 'Î™Ï‰Î¬Î½Î½Î·Ï‚', 'yanni': 'Î™Ï‰Î¬Î½Î½Î·Ï‚', 'giannakis': 'Î™Ï‰Î¬Î½Î½Î·Ï‚',
    'yannakis': 'Î™Ï‰Î¬Î½Î½Î·Ï‚', 'giannos': 'Î™Ï‰Î¬Î½Î½Î·Ï‚', 'yannos': 'Î™Ï‰Î¬Î½Î½Î·Ï‚',
    'john': 'Î™Ï‰Î¬Î½Î½Î·Ï‚', 'johnny': 'Î™Ï‰Î¬Î½Î½Î·Ï‚', 'ian': 'Î™Ï‰Î¬Î½Î½Î·Ï‚', 'sean': 'Î™Ï‰Î¬Î½Î½Î·Ï‚',
    # Dimitrios
    'dimitrios': 'Î”Î·Î¼Î®Ï„ÏÎ¹Î¿Ï‚', 'demetrios': 'Î”Î·Î¼Î®Ï„ÏÎ¹Î¿Ï‚', 'dhmhtrios': 'Î”Î·Î¼Î®Ï„ÏÎ¹Î¿Ï‚',
    'dimitris': 'Î”Î·Î¼Î®Ï„ÏÎ¹Î¿Ï‚', 'dimhtris': 'Î”Î·Î¼Î®Ï„ÏÎ¹Î¿Ï‚', 'demetris': 'Î”Î·Î¼Î®Ï„ÏÎ¹Î¿Ï‚',
    'demitris': 'Î”Î·Î¼Î®Ï„ÏÎ¹Î¿Ï‚', 'dimitrakis': 'Î”Î·Î¼Î®Ï„ÏÎ¹Î¿Ï‚', 'mitsos': 'Î”Î·Î¼Î®Ï„ÏÎ¹Î¿Ï‚',
    'mimis': 'Î”Î·Î¼Î®Ï„ÏÎ¹Î¿Ï‚', 'demetrius': 'Î”Î·Î¼Î®Ï„ÏÎ¹Î¿Ï‚', 'james': 'Î”Î·Î¼Î®Ï„ÏÎ¹Î¿Ï‚',
    'jim': 'Î”Î·Î¼Î®Ï„ÏÎ¹Î¿Ï‚', 'jimmy': 'Î”Î·Î¼Î®Ï„ÏÎ¹Î¿Ï‚',
    # Konstantinos
    'konstantinos': 'ÎšÏ‰Î½ÏƒÏ„Î±Î½Ï„Î¯Î½Î¿Ï‚', 'constantinos': 'ÎšÏ‰Î½ÏƒÏ„Î±Î½Ï„Î¯Î½Î¿Ï‚',
    'costantinos': 'ÎšÏ‰Î½ÏƒÏ„Î±Î½Ï„Î¯Î½Î¿Ï‚', 'kostas': 'ÎšÏ‰Î½ÏƒÏ„Î±Î½Ï„Î¯Î½Î¿Ï‚',
    'costas': 'ÎšÏ‰Î½ÏƒÏ„Î±Î½Ï„Î¯Î½Î¿Ï‚', 'kostis': 'ÎšÏ‰Î½ÏƒÏ„Î±Î½Ï„Î¯Î½Î¿Ï‚', 'kwstas': 'ÎšÏ‰Î½ÏƒÏ„Î±Î½Ï„Î¯Î½Î¿Ï‚',
    'costis': 'ÎšÏ‰Î½ÏƒÏ„Î±Î½Ï„Î¯Î½Î¿Ï‚', 'kostakis': 'ÎšÏ‰Î½ÏƒÏ„Î±Î½Ï„Î¯Î½Î¿Ï‚', 'dinos': 'ÎšÏ‰Î½ÏƒÏ„Î±Î½Ï„Î¯Î½Î¿Ï‚',
    'ntinos': 'ÎšÏ‰Î½ÏƒÏ„Î±Î½Ï„Î¯Î½Î¿Ï‚', 'tino': 'ÎšÏ‰Î½ÏƒÏ„Î±Î½Ï„Î¯Î½Î¿Ï‚', 'constantine': 'ÎšÏ‰Î½ÏƒÏ„Î±Î½Ï„Î¯Î½Î¿Ï‚',
    'gus': 'ÎšÏ‰Î½ÏƒÏ„Î±Î½Ï„Î¯Î½Î¿Ï‚', 'costa': 'ÎšÏ‰Î½ÏƒÏ„Î±Î½Ï„Î¯Î½Î¿Ï‚', 'dean': 'ÎšÏ‰Î½ÏƒÏ„Î±Î½Ï„Î¯Î½Î¿Ï‚',
    # Nikolaos
    'nikolaos': 'ÎÎ¹ÎºÏŒÎ»Î±Î¿Ï‚', 'nicolas': 'ÎÎ¹ÎºÏŒÎ»Î±Î¿Ï‚', 'nicolaos': 'ÎÎ¹ÎºÏŒÎ»Î±Î¿Ï‚',
    'nikos': 'ÎÎ¹ÎºÏŒÎ»Î±Î¿Ï‚', 'nicos': 'ÎÎ¹ÎºÏŒÎ»Î±Î¿Ï‚', 'nikolas': 'ÎÎ¹ÎºÏŒÎ»Î±Î¿Ï‚',
    'niko': 'ÎÎ¹ÎºÏŒÎ»Î±Î¿Ï‚', 'nikolakis': 'ÎÎ¹ÎºÏŒÎ»Î±Î¿Ï‚', 'nick': 'ÎÎ¹ÎºÏŒÎ»Î±Î¿Ï‚',
    'nicholas': 'ÎÎ¹ÎºÏŒÎ»Î±Î¿Ï‚', 'nico': 'ÎÎ¹ÎºÏŒÎ»Î±Î¿Ï‚', 'nicky': 'ÎÎ¹ÎºÏŒÎ»Î±Î¿Ï‚',
    # Panagiotis
    'panagiotis': 'Î Î±Î½Î±Î³Î¹ÏŽÏ„Î·Ï‚', 'panayiotis': 'Î Î±Î½Î±Î³Î¹ÏŽÏ„Î·Ï‚',
    'panagiotes': 'Î Î±Î½Î±Î³Î¹ÏŽÏ„Î·Ï‚', 'panos': 'Î Î±Î½Î±Î³Î¹ÏŽÏ„Î·Ï‚', 'panagis': 'Î Î±Î½Î±Î³Î¹ÏŽÏ„Î·Ï‚',
    'panagiotakis': 'Î Î±Î½Î±Î³Î¹ÏŽÏ„Î·Ï‚', 'notis': 'Î Î±Î½Î±Î³Î¹ÏŽÏ„Î·Ï‚', 'pano': 'Î Î±Î½Î±Î³Î¹ÏŽÏ„Î·Ï‚',
    # Vasileios
    'vasileios': 'Î’Î±ÏƒÎ¯Î»ÎµÎ¹Î¿Ï‚', 'vasilios': 'Î’Î±ÏƒÎ¯Î»ÎµÎ¹Î¿Ï‚', 'basileios': 'Î’Î±ÏƒÎ¯Î»ÎµÎ¹Î¿Ï‚',
    'vasilis': 'Î’Î±ÏƒÎ¯Î»ÎµÎ¹Î¿Ï‚', 'vassilis': 'Î’Î±ÏƒÎ¯Î»ÎµÎ¹Î¿Ï‚', 'basilis': 'Î’Î±ÏƒÎ¯Î»ÎµÎ¹Î¿Ï‚',
    'vasilakis': 'Î’Î±ÏƒÎ¯Î»ÎµÎ¹Î¿Ï‚', 'bill': 'Î’Î±ÏƒÎ¯Î»ÎµÎ¹Î¿Ï‚', 'billy': 'Î’Î±ÏƒÎ¯Î»ÎµÎ¹Î¿Ï‚',
    'basil': 'Î’Î±ÏƒÎ¯Î»ÎµÎ¹Î¿Ï‚', 'william': 'Î’Î±ÏƒÎ¯Î»ÎµÎ¹Î¿Ï‚',
    # Christos
    'christos': 'Î§ÏÎ®ÏƒÏ„Î¿Ï‚', 'xristos': 'Î§ÏÎ®ÏƒÏ„Î¿Ï‚', 'chrhstos': 'Î§ÏÎ®ÏƒÏ„Î¿Ï‚',
    'khristos': 'Î§ÏÎ®ÏƒÏ„Î¿Ï‚', 'hristos': 'Î§ÏÎ®ÏƒÏ„Î¿Ï‚', 'christakis': 'Î§ÏÎ®ÏƒÏ„Î¿Ï‚',
    'chris': 'Î§ÏÎ®ÏƒÏ„Î¿Ï‚', 'christopher': 'Î§ÏÎ®ÏƒÏ„Î¿Ï‚', 'christian': 'Î§ÏÎ®ÏƒÏ„Î¿Ï‚',
    # Athanasios
    'athanasios': 'Î‘Î¸Î±Î½Î¬ÏƒÎ¹Î¿Ï‚', 'a8anasios': 'Î‘Î¸Î±Î½Î¬ÏƒÎ¹Î¿Ï‚', 'atanasios': 'Î‘Î¸Î±Î½Î¬ÏƒÎ¹Î¿Ï‚',
    'thanasis': 'Î‘Î¸Î±Î½Î¬ÏƒÎ¹Î¿Ï‚', '8anasis': 'Î‘Î¸Î±Î½Î¬ÏƒÎ¹Î¿Ï‚', 'thanos': 'Î‘Î¸Î±Î½Î¬ÏƒÎ¹Î¿Ï‚',
    'nasos': 'Î‘Î¸Î±Î½Î¬ÏƒÎ¹Î¿Ï‚', 'thanassakis': 'Î‘Î¸Î±Î½Î¬ÏƒÎ¹Î¿Ï‚', 'arthur': 'Î‘Î¸Î±Î½Î¬ÏƒÎ¹Î¿Ï‚',
    # Michail
    'michail': 'ÎœÎ¹Ï‡Î±Î®Î»', 'mixail': 'ÎœÎ¹Ï‡Î±Î®Î»', 'mihail': 'ÎœÎ¹Ï‡Î±Î®Î»',
    'michael': 'ÎœÎ¹Ï‡Î±Î®Î»', 'michalis': 'ÎœÎ¹Ï‡Î±Î®Î»', 'mixalis': 'ÎœÎ¹Ï‡Î±Î®Î»',
    'mihalis': 'ÎœÎ¹Ï‡Î±Î®Î»', 'michalakis': 'ÎœÎ¹Ï‡Î±Î®Î»', 'mikis': 'ÎœÎ¹Ï‡Î±Î®Î»',
    'mike': 'ÎœÎ¹Ï‡Î±Î®Î»', 'mick': 'ÎœÎ¹Ï‡Î±Î®Î»', 'mickey': 'ÎœÎ¹Ï‡Î±Î®Î»',
    # Evangelos
    'evangelos': 'Î•Ï…Î¬Î³Î³ÎµÎ»Î¿Ï‚', 'euaggelos': 'Î•Ï…Î¬Î³Î³ÎµÎ»Î¿Ï‚', 'evagelos': 'Î•Ï…Î¬Î³Î³ÎµÎ»Î¿Ï‚',
    'vangelis': 'Î•Ï…Î¬Î³Î³ÎµÎ»Î¿Ï‚', 'vaggelis': 'Î•Ï…Î¬Î³Î³ÎµÎ»Î¿Ï‚', 'evan': 'Î•Ï…Î¬Î³Î³ÎµÎ»Î¿Ï‚',
    # Stavros, Spyridon, Andreas, Alexandros, Pavlos, Petros, Ilias, Alexis
    'stavros': 'Î£Ï„Î±ÏÏÎ¿Ï‚', 'stauros': 'Î£Ï„Î±ÏÏÎ¿Ï‚', 'steve': 'Î£Ï„Î±ÏÏÎ¿Ï‚',
    'spyridon': 'Î£Ï€Ï…ÏÎ¯Î´Ï‰Î½', 'spyros': 'Î£Ï€Ï…ÏÎ¯Î´Ï‰Î½', 'spiros': 'Î£Ï€Ï…ÏÎ¯Î´Ï‰Î½',
    'andreas': 'Î‘Î½Î´ÏÎ­Î±Ï‚', 'andres': 'Î‘Î½Î´ÏÎ­Î±Ï‚', 'andrew': 'Î‘Î½Î´ÏÎ­Î±Ï‚', 'andy': 'Î‘Î½Î´ÏÎ­Î±Ï‚',
    'alexandros': 'Î‘Î»Î­Î¾Î±Î½Î´ÏÎ¿Ï‚', 'aleksandros': 'Î‘Î»Î­Î¾Î±Î½Î´ÏÎ¿Ï‚', 'alex': 'Î‘Î»Î­Î¾Î±Î½Î´ÏÎ¿Ï‚',
    'alekos': 'Î‘Î»Î­Î¾Î±Î½Î´ÏÎ¿Ï‚', 'alexander': 'Î‘Î»Î­Î¾Î±Î½Î´ÏÎ¿Ï‚',
    'pavlos': 'Î Î±ÏÎ»Î¿Ï‚', 'paulos': 'Î Î±ÏÎ»Î¿Ï‚', 'paul': 'Î Î±ÏÎ»Î¿Ï‚',
    'petros': 'Î Î­Ï„ÏÎ¿Ï‚', 'peter': 'Î Î­Ï„ÏÎ¿Ï‚', 'pete': 'Î Î­Ï„ÏÎ¿Ï‚',
    'ilias': 'Î—Î»Î¯Î±Ï‚', 'elias': 'Î—Î»Î¯Î±Ï‚', 'hlias': 'Î—Î»Î¯Î±Ï‚',
    'alexis': 'Î‘Î»Î­Î¾Î·Ï‚', 'aleksis': 'Î‘Î»Î­Î¾Î·Ï‚', 'ale3is': 'Î‘Î»Î­Î¾Î·Ï‚',
    # Maria
    'maria': 'ÎœÎ±ÏÎ¯Î±', 'maroula': 'ÎœÎ±ÏÎ¯Î±', 'maritsa': 'ÎœÎ±ÏÎ¯Î±',
    'maraki': 'ÎœÎ±ÏÎ¯Î±', 'marika': 'ÎœÎ±ÏÎ¯Î±', 'marw': 'ÎœÎ±ÏÎ¯Î±',
    'mary': 'ÎœÎ±ÏÎ¯Î±', 'marie': 'ÎœÎ±ÏÎ¯Î±', 'miriam': 'ÎœÎ±ÏÎ¯Î±',
    # Eleni
    'eleni': 'Î•Î»Î­Î½Î·', 'heleni': 'Î•Î»Î­Î½Î·', 'elenh': 'Î•Î»Î­Î½Î·',
    'elenoula': 'Î•Î»Î­Î½Î·', 'nitsa': 'Î•Î»Î­Î½Î·', 'lena': 'Î•Î»Î­Î½Î·',
    'lenio': 'Î•Î»Î­Î½Î·', 'elenitsa': 'Î•Î»Î­Î½Î·', 'elli': 'Î•Î»Î­Î½Î·', 'ellie': 'Î•Î»Î­Î½Î·',
    'helen': 'Î•Î»Î­Î½Î·', 'helena': 'Î•Î»Î­Î½Î·', 'ellen': 'Î•Î»Î­Î½Î·', 'elaine': 'Î•Î»Î­Î½Î·',
    # Aikaterini
    'aikaterini': 'Î‘Î¹ÎºÎ±Ï„ÎµÏÎ¯Î½Î·', 'ekaterini': 'Î‘Î¹ÎºÎ±Ï„ÎµÏÎ¯Î½Î·',
    'katerina': 'Î‘Î¹ÎºÎ±Ï„ÎµÏÎ¯Î½Î·', 'kaiti': 'Î‘Î¹ÎºÎ±Ï„ÎµÏÎ¯Î½Î·', 'katia': 'Î‘Î¹ÎºÎ±Ï„ÎµÏÎ¯Î½Î·',
    'keti': 'Î‘Î¹ÎºÎ±Ï„ÎµÏÎ¯Î½Î·', 'katina': 'Î‘Î¹ÎºÎ±Ï„ÎµÏÎ¯Î½Î·', 'rina': 'Î‘Î¹ÎºÎ±Ï„ÎµÏÎ¯Î½Î·',
    'rena': 'Î‘Î¹ÎºÎ±Ï„ÎµÏÎ¯Î½Î·', 'catherine': 'Î‘Î¹ÎºÎ±Ï„ÎµÏÎ¯Î½Î·', 'kate': 'Î‘Î¹ÎºÎ±Ï„ÎµÏÎ¯Î½Î·',
    'katie': 'Î‘Î¹ÎºÎ±Ï„ÎµÏÎ¯Î½Î·', 'katy': 'Î‘Î¹ÎºÎ±Ï„ÎµÏÎ¯Î½Î·', 'cathy': 'Î‘Î¹ÎºÎ±Ï„ÎµÏÎ¯Î½Î·',
    # Vasiliki
    'vasiliki': 'Î’Î±ÏƒÎ¹Î»Î¹ÎºÎ®', 'vassiliki': 'Î’Î±ÏƒÎ¹Î»Î¹ÎºÎ®', 'basiliki': 'Î’Î±ÏƒÎ¹Î»Î¹ÎºÎ®',
    'vaso': 'Î’Î±ÏƒÎ¹Î»Î¹ÎºÎ®', 'vasso': 'Î’Î±ÏƒÎ¹Î»Î¹ÎºÎ®', 'vasoula': 'Î’Î±ÏƒÎ¹Î»Î¹ÎºÎ®',
    'viki': 'Î’Î±ÏƒÎ¹Î»Î¹ÎºÎ®', 'vasiloula': 'Î’Î±ÏƒÎ¹Î»Î¹ÎºÎ®', 'vicky': 'Î’Î±ÏƒÎ¹Î»Î¹ÎºÎ®',
    'victoria': 'Î’Î±ÏƒÎ¹Î»Î¹ÎºÎ®', 'bessie': 'Î’Î±ÏƒÎ¹Î»Î¹ÎºÎ®',
    # Sofia
    'sofia': 'Î£Î¿Ï†Î¯Î±', 'sophia': 'Î£Î¿Ï†Î¯Î±', 'swfia': 'Î£Î¿Ï†Î¯Î±',
    'sofi': 'Î£Î¿Ï†Î¯Î±', 'sofoula': 'Î£Î¿Ï†Î¯Î±', 'fifi': 'Î£Î¿Ï†Î¯Î±',
    'sofaki': 'Î£Î¿Ï†Î¯Î±', 'sophie': 'Î£Î¿Ï†Î¯Î±',
    # Other female names
    'dimitra': 'Î”Î®Î¼Î·Ï„ÏÎ±', 'demetra': 'Î”Î®Î¼Î·Ï„ÏÎ±', 'dimitroula': 'Î”Î®Î¼Î·Ï„ÏÎ±',
    'anastasia': 'Î‘Î½Î±ÏƒÏ„Î±ÏƒÎ¯Î±', 'natasa': 'Î‘Î½Î±ÏƒÏ„Î±ÏƒÎ¯Î±', 'tassia': 'Î‘Î½Î±ÏƒÏ„Î±ÏƒÎ¯Î±',
    'panagiota': 'Î Î±Î½Î±Î³Î¹ÏŽÏ„Î±', 'giota': 'Î Î±Î½Î±Î³Î¹ÏŽÏ„Î±', 'yiota': 'Î Î±Î½Î±Î³Î¹ÏŽÏ„Î±',
    'konstantina': 'ÎšÏ‰Î½ÏƒÏ„Î±Î½Ï„Î¯Î½Î±', 'ntina': 'ÎšÏ‰Î½ÏƒÏ„Î±Î½Ï„Î¯Î½Î±', 'dina': 'ÎšÏ‰Î½ÏƒÏ„Î±Î½Ï„Î¯Î½Î±',
    'evangelia': 'Î•Ï…Î±Î³Î³ÎµÎ»Î¯Î±', 'eva': 'Î•Ï…Î±Î³Î³ÎµÎ»Î¯Î±', 'valia': 'Î•Ï…Î±Î³Î³ÎµÎ»Î¯Î±',
    'paraskevi': 'Î Î±ÏÎ±ÏƒÎºÎµÏ…Î®', 'voula': 'Î Î±ÏÎ±ÏƒÎºÎµÏ…Î®', 'evi': 'Î Î±ÏÎ±ÏƒÎºÎµÏ…Î®',
    'stavroula': 'Î£Ï„Î±Ï…ÏÎ¿ÏÎ»Î±', 'roula': 'Î£Ï„Î±Ï…ÏÎ¿ÏÎ»Î±', 'toula': 'Î£Ï„Î±Ï…ÏÎ¿ÏÎ»Î±',
    'chrysoula': 'Î§ÏÏ…ÏƒÎ¿ÏÎ»Î±', 'xrysoula': 'Î§ÏÏ…ÏƒÎ¿ÏÎ»Î±', 'soula': 'Î§ÏÏ…ÏƒÎ¿ÏÎ»Î±',
    'kyriaki': 'ÎšÏ…ÏÎ¹Î±ÎºÎ®', 'koula': 'ÎšÏ…ÏÎ¹Î±ÎºÎ®',
    'anna': 'Î†Î½Î½Î±', 'annoula': 'Î†Î½Î½Î±', 'annie': 'Î†Î½Î½Î±',
    'christina': 'Î§ÏÎ¹ÏƒÏ„Î¯Î½Î±', 'xristina': 'Î§ÏÎ¹ÏƒÏ„Î¯Î½Î±', 'tina': 'Î§ÏÎ¹ÏƒÏ„Î¯Î½Î±',
    'marina': 'ÎœÎ±ÏÎ¯Î½Î±',
    'irene': 'Î•Î¹ÏÎ®Î½Î·', 'eirini': 'Î•Î¹ÏÎ®Î½Î·',
    'diana': 'Î”Î¹Î¬Î½Î±',
}

HIGH_COLLISION_NAMES = {
    'maria', 'sofia', 'sophia', 'anna', 'helen', 'nick',
    'george', 'alex', 'dean', 'costa', 'peter', 'paul',
    'christina', 'marina', 'irene', 'diana', 'niko', 'nico', 'andreas',
}

DISTINCTIVE_GREEK_SPELLINGS = {
    # Male - Georgios
    'giorgos', 'yiorgos', 'yorgos', 'yorgo', 'gewrgios',
    # Male - Ioannis
    'giannis', 'yannis', 'yiannis', 'ioannis', 'giannos',
    # Male - Nikolaos
    'nikos', 'nikolaos', 'nikolas', 'nikolakis',
    # Male - Dimitrios
    'dimitris', 'dimitrios', 'demetrios', 'dimhtris',
    # Male - Konstantinos
    'kostas', 'konstantinos', 'kostis', 'kwstas',
    # Male - Vasileios
    'vasilis', 'vasileios', 'vassilis', 'vasilakis',
    # Male - Panagiotis
    'panagiotis', 'panayiotis', 'panos', 'panagis',
    # Male - Athanasios
    'athanasios', 'thanasis', 'thanos', 'nasos',
    # Male - Evangelos
    'evangelos', 'vangelis', 'vaggelis', 'euaggelos',
    # Male - Christos
    'xristos', 'christos', 'christakis',
    # Male - Michail
    'michalis', 'mixalis', 'mihalis', 'michalakis',
    # Male - Stavros/Spyridon
    'stavros', 'stauros', 'spyros', 'spyridon', 'spiros',
    # Female - Eleni
    'eleni', 'elenh', 'elenitsa',
    # Female - Vasiliki
    'vasiliki', 'vassiliki', 'vaso', 'vasoula',
    # Female - Dimitra
    'dimitra', 'demetra', 'dimitroula',
    # Female - Panagiota
    'panagiota', 'giota', 'yiota',
}

REGIONAL_DIAGNOSTIC_NAMES = {
    'tsambikos': {'region': 'Rhodes', 'confidence': 0.95, 'exclusive': True},
    'tsampikos': {'region': 'Rhodes', 'confidence': 0.95, 'exclusive': True},
    'tsampika': {'region': 'Rhodes', 'confidence': 0.95, 'exclusive': True},
    'gerasimos': {'region': 'Cephalonia', 'confidence': 0.95, 'exclusive': False},
    'gerasimia': {'region': 'Cephalonia', 'confidence': 0.95, 'exclusive': False},
    'manousos': {'region': 'Crete', 'confidence': 0.95, 'exclusive': True},
    'manolis': {'region': 'Crete', 'confidence': 0.85, 'exclusive': False},
    'sifis': {'region': 'Crete', 'confidence': 0.90, 'exclusive': False},
    'spyridon': {'region': 'Corfu', 'confidence': 0.70, 'exclusive': False},
    'spyridoula': {'region': 'Corfu', 'confidence': 0.70, 'exclusive': False},
    'minas': {'region': 'Crete', 'confidence': 0.70, 'exclusive': False},
    'stratis': {'region': 'Lesbos', 'confidence': 0.90, 'exclusive': False},
    'panais': {'region': 'Chios', 'confidence': 0.90, 'exclusive': False},
    'androulla': {'region': 'Cyprus', 'confidence': 0.95, 'exclusive': True},
    'yiorkis': {'region': 'Cyprus', 'confidence': 0.95, 'exclusive': True},
    'styllis': {'region': 'Cyprus', 'confidence': 0.90, 'exclusive': False},
}

CONVERGENT_DIMINUTIVES = {
    'takis': ['ÎšÏ‰Î½ÏƒÏ„Î±Î½Ï„Î¯Î½Î¿Ï‚', 'Î Î±Î½Î±Î³Î¹ÏŽÏ„Î·Ï‚', 'Î”Î·Î¼Î®Ï„ÏÎ¹Î¿Ï‚', 'Î‘Î½Î±ÏƒÏ„Î¬ÏƒÎ¹Î¿Ï‚', 'Î§ÏÎ®ÏƒÏ„Î¿Ï‚', 'Î‘Î½Ï„ÏŽÎ½Î¹Î¿Ï‚'],
    'sakis': ['Î‘Î¸Î±Î½Î¬ÏƒÎ¹Î¿Ï‚', 'Î‘Î½Î±ÏƒÏ„Î¬ÏƒÎ¹Î¿Ï‚', 'Î‘Î»Î­Î¾Î±Î½Î´ÏÎ¿Ï‚'],
    'makis': ['ÎœÎ¹Ï‡Î±Î®Î»', 'ÎœÎ¬ÏÎºÎ¿Ï‚', 'Î•Î¼Î¼Î±Î½Î¿Ï…Î®Î»', 'Î§Î±ÏÎ¬Î»Î±Î¼Ï€Î¿Ï‚', 'Î”Î·Î¼Î®Ï„ÏÎ¹Î¿Ï‚'],
    'lakis': ['Î’Î±ÏƒÎ¯Î»ÎµÎ¹Î¿Ï‚', 'ÎÎ¹ÎºÏŒÎ»Î±Î¿Ï‚', 'Î—Î»Î¯Î±Ï‚', 'Î£Ï„Ï…Î»Î¹Î±Î½ÏŒÏ‚'],
    'roula': ['Î£Ï„Î±Ï…ÏÎ¿ÏÎ»Î±', 'Î”Î®Î¼Î·Ï„ÏÎ±', 'Î˜ÎµÎ¿Î´ÏŽÏÎ±', 'Î‘ÏÎ³Ï…ÏÏŽ', 'Î‘ÏÎµÏ„Î®'],
    'koula': ['ÎšÏ…ÏÎ¹Î±ÎºÎ®', 'Î£Ï„Î±Ï…ÏÎ¿ÏÎ»Î±', 'Î’Î±ÏƒÎ¹Î»Î¹ÎºÎ®'],
    'voula': ['Î Î±ÏÎ±ÏƒÎºÎµÏ…Î®', 'Î£Ï„Î±Ï…ÏÎ¿ÏÎ»Î±'],
    'soula': ['Î‘Î½Î±ÏƒÏ„Î±ÏƒÎ¯Î±', 'Î§ÏÏ…ÏƒÎ¿ÏÎ»Î±', 'Î Î±ÏÎ±ÏƒÎºÎµÏ…Î®'],
}

DIASPORA_CONFIDENCE = {
    'james': 0.55, 'jim': 0.55, 'jimmy': 0.55, 
    'ian': 0.65, 'gus': 0.60, 'bessie': 0.50
}
```

### 6.3 Prefix Patterns

**File:** `vip_engine/data/prefix_patterns.py`

```python
"""
Greek semantic prefix patterns.
"""

SEMANTIC_PREFIXES = {
    'papa': {
        'variants': ('papa', 'pappa'),
        'meaning': 'priest descendant',
        'confidence': 0.85,
    },
    'hatzi': {
        'variants': ('hatzi', 'hadji', 'chatzi', 'xatzi', 'hatji'),
        'meaning': 'pilgrim',
        'confidence': 0.90,
    },
    'kara': {
        'variants': ('kara', 'cara'),
        'meaning': 'Turkish black/brave',
        'confidence': 0.80,
    },
    'konto': {
        'variants': ('konto', 'conto', 'kondo', 'condo'),
        'meaning': 'short stature',
        'confidence': 0.80,
    },
}
```

---

## 7. Normalization Pipeline

**File:** `vip_engine/normalizer.py`

### 7.1 Stage 0: Username Normalization

```python
"""
VIP Engine normalization functions.
Per Constitution Article III: 10-step order-dependent pipeline.
"""

import re

INFORMAL_MAPPINGS = {'8': 'th', '3': 'x', '4': 'ps'}

def normalize_username(username: str) -> list[str]:
    """
    Stage 0: Clean and tokenize username.
    NOTE: Does NOT degeminate - Layer 1 needs raw double consonants.
    
    Args:
        username: Raw Instagram username
    
    Returns:
        List of cleaned tokens (min 2 chars each)
    """
    result = username.lower()
    
    # Apply informal mappings
    for informal, standard in INFORMAL_MAPPINGS.items():
        result = result.replace(informal, standard)
    
    # Remove numbers
    result = re.sub(r'[0-9]+', '', result)
    
    # Split on delimiters
    tokens = re.split(r'[_\-\.~]+', result)
    
    # Clean and filter
    cleaned = []
    for token in tokens:
        token = re.sub(r'[^a-zA-Z]', '', token)
        if len(token) >= 2:
            cleaned.append(token)
    
    return cleaned
```

### 7.2 Full Phonetic Normalization (Layer 2)

```python
def normalize_complete(token: str) -> str:
    """
    Complete 10-step phonetic normalization.
    ORDER IS CRITICAL - do not reorder steps.
    
    Args:
        token: Input token to normalize
    
    Returns:
        Phonetically normalized string
    """
    result = token.lower()
    
    # Step 1: Informal keyboard mappings
    result = result.replace('8', 'th')
    result = result.replace('3', 'x')
    result = result.replace('4', 'ps')
    
    # Step 2: Classical spellings
    result = result.replace('ph', 'f')
    result = result.replace('rh', 'r')
    result = result.replace('ks', 'x')  # v3.2 fix
    
    # Step 3: Î±Ï…/ÎµÏ… normalization (to voiced form)
    result = result.replace('af', 'av')
    result = result.replace('ef', 'ev')
    result = result.replace('au', 'av')
    result = result.replace('eu', 'ev')
    
    # Step 4: Chi standardization
    result = result.replace('ch', 'x')
    result = result.replace('kh', 'x')
    
    # Step 5: Gamma palatalization (v3.2 fix: prevent double-yi)
    result = re.sub(r'gi([aeiou])', r'yi\1', result)
    result = re.sub(r'j([aeiou])', r'yi\1', result)
    result = re.sub(r'^y(?!i)([aeiou])', r'yi\1', result)  # word-initial only
    result = result.replace('gg', 'ng')
    
    # Step 6: Î¼Ï€/Î½Ï„/Î³Îº normalization (initial position)
    for pattern, canonical in [('mp', 'b'), ('mb', 'b'), ('nt', 'd'),
                                ('nd', 'd'), ('gk', 'g'), ('nk', 'g'), ('ng', 'g')]:
        if result.startswith(pattern):
            result = canonical + result[len(pattern):]
            break
    
    # Step 7: Iotacism convergence
    result = result.replace('ei', 'i')
    result = result.replace('oi', 'i')
    result = result.replace('ee', 'i')
    
    # Step 8: Omega normalization
    result = result.replace('w', 'o')
    
    # Step 9: Degemination
    result = re.sub(r'([bcdfghjklmnpqrstvwxz])\1+', r'\1', result)
    
    return result
```

---

## 8. Layer 1: Surname Detection

**File:** `vip_engine/layer1_surname.py`

```python
"""
Layer 1: Greek surname suffix detection.
Per Constitution Article III: Pattern ordering is longest-first, -ou last.
"""

import re
from typing import Optional, Dict, Any, Tuple

from .data.surname_patterns import (
    SUFFIX_PATTERNS,
    CYPRIOT_EXCLUSIVE_STEMS,
    CYPRIOT_STRONG_STEMS,
    CYPRIOT_WEAK_STEMS,
    ENGLISH_FALSE_POSITIVES,
)


def get_minimum_stem_length(suffix: str) -> int:
    """
    Return minimum stem length for each suffix.
    v3.1: Increased for high-risk patterns.
    
    Args:
        suffix: The suffix being matched (e.g., '-ellis', '-ou')
    
    Returns:
        Minimum required stem length (2 or 3)
    """
    HIGH_RISK_SUFFIXES = {'-ellis', '-allis', '-eas', '-ou'}
    
    if suffix in HIGH_RISK_SUFFIXES:
        return 3  # Stricter validation
    else:
        return 2  # Standard validation


def is_likely_false_positive(stem: str, suffix: str) -> bool:
    """
    Check if stem+suffix matches known English name pattern.
    
    Args:
        stem: The stem portion of the name (e.g., 'el' from 'ellis')
        suffix: The detected suffix (e.g., '-ellis')
    
    Returns:
        True if this is likely an English name false positive
    """
    if suffix in ENGLISH_FALSE_POSITIVES:
        full_name = stem.lower() + suffix.replace('-', '')
        if full_name in ENGLISH_FALSE_POSITIVES[suffix]:
            return True
    return False


def boost_ou_confidence(stem: str, base_confidence: float = 0.50) -> Tuple[float, Optional[bool], str]:
    """
    Boost confidence for -ou endings based on stem recognition.
    
    v3.1 Tiers:
    - Exclusive Cypriot stems â†’ 0.90
    - Strong Cypriot stems   â†’ 0.75
    - Weak Cypriot stems     â†’ 0.60
    - Partial match (4+ chars) â†’ 0.55
    - Unknown â†’ keep base (0.50)
    
    Args:
        stem: The part before -ou (e.g., 'georgi' from 'georgiou')
        base_confidence: Starting confidence (0.50 for ambiguous -ou)
    
    Returns:
        tuple: (boosted_confidence, is_cypriot, tier)
        - is_cypriot: True (confirmed), False (not), None (ambiguous)
    """
    stem_lower = stem.lower()
    
    # Tier 1: Exclusive Cypriot stems (very high confidence)
    if stem_lower in CYPRIOT_EXCLUSIVE_STEMS:
        return (0.90, True, 'exclusive')
    
    # Tier 2: Strong Cypriot stems (high confidence)
    if stem_lower in CYPRIOT_STRONG_STEMS:
        return (0.75, True, 'strong')
    
    # Tier 3: Weak Cypriot stems (medium confidence)
    if stem_lower in CYPRIOT_WEAK_STEMS:
        return (0.60, None, 'weak')  # None = ambiguous (could be feminine mainland)
    
    # Tier 4: Partial matches (stem might be truncated)
    all_cypriot_stems = CYPRIOT_EXCLUSIVE_STEMS | CYPRIOT_STRONG_STEMS | CYPRIOT_WEAK_STEMS
    for cypriot_stem in all_cypriot_stems:
        if len(stem_lower) >= 4 and cypriot_stem.startswith(stem_lower[:4]):
            return (0.55, None, 'partial')  # Ambiguous
    
    # Tier 5: No match - keep base confidence
    return (base_confidence, False, 'unknown')


def check_surname_suffix(token: str) -> Optional[Dict[str, Any]]:
    """
    Check if token ends with a Greek surname suffix.
    Returns match details with Cypriot detection.
    
    v3.1 changes:
    - Pattern ordering fixed (longest-first)
    - 3-tier Cypriot stem detection
    - False positive mitigation
    - Variable minimum stem length
    
    Args:
        token: The input token to check (post Stage 0 normalization)
    
    Returns:
        Dict with match details or None if no match
    """
    token_lower = token.lower()
    
    for pattern, suffix, region, confidence in SUFFIX_PATTERNS:
        match = re.search(pattern, token_lower, re.IGNORECASE)
        if match:
            stem = token_lower[:match.start()]
            
            # Get minimum stem length for this suffix
            min_stem = get_minimum_stem_length(suffix)
            if len(stem) < min_stem:
                continue
            
            # Check for false positives
            if is_likely_false_positive(stem, suffix):
                continue
            
            # Initialize Cypriot detection
            is_cypriot = False
            cypriot_confidence = 0.0
            cypriot_tier = None
            
            # High confidence: double-lambda patterns
            if suffix in ['-oulla', '-oullis', '-oullis/-oulla']:
                is_cypriot = True
                cypriot_confidence = 0.85
                cypriot_tier = 'double_lambda'
            
            # Variable confidence: -ou with stem analysis
            elif suffix == '-ou':
                boosted, is_cyp, tier = boost_ou_confidence(stem)
                confidence = boosted
                is_cypriot = is_cyp
                cypriot_confidence = boosted if is_cyp else 0.0
                cypriot_tier = tier
            
            return {
                'token': token,
                'suffix': suffix,
                'stem': stem,
                'region': region,
                'confidence': confidence,
                'is_cypriot': is_cypriot,
                'cypriot_confidence': cypriot_confidence,
                'cypriot_tier': cypriot_tier,
                'family_id': stem.upper(),
                'layer': 'surname_suffix'
            }
    
    return None
```

---

## 9. Layer 2: First Name Detection

**File:** `vip_engine/layer2_firstname.py`

```python
"""
Layer 2: Greek first name detection.
Handles phonetic matching, collision detection, and regional diagnostics.
"""

from typing import Optional, Dict, Any

from .normalizer import normalize_complete
from .data.firstname_index import (
    FIRST_NAME_INDEX,
    HIGH_COLLISION_NAMES,
    DISTINCTIVE_GREEK_SPELLINGS,
    REGIONAL_DIAGNOSTIC_NAMES,
    CONVERGENT_DIMINUTIVES,
    DIASPORA_CONFIDENCE,
)


def get_first_name_confidence(name: str, has_greek_surname: bool) -> float:
    """
    Adjust confidence based on collision risk.
    
    Args:
        name: The matched name
        has_greek_surname: Whether a Greek surname was also detected
    
    Returns:
        Confidence score for this first name match
    """
    name_lower = name.lower()
    
    # Distinctive spellings get full confidence standalone
    if name_lower in DISTINCTIVE_GREEK_SPELLINGS:
        return 0.95
    
    # HIGH_COLLISION requires corroboration
    if name_lower in HIGH_COLLISION_NAMES:
        if has_greek_surname:
            return 0.80  # Corroborated
        else:
            return 0.55  # Standalone - low confidence
    
    # Default for recognized Greek name (in equivalence class but not in either set)
    return 0.85


def check_first_name(token: str, has_greek_surname: bool = False) -> Optional[Dict[str, Any]]:
    """
    Check if token matches a Greek first name.
    
    Detection Flow:
    1. Apply phonetic normalization
    2. Direct lookup in FIRST_NAME_INDEX
    3. Check DISTINCTIVE_GREEK_SPELLINGS
    4. Check regional diagnostic names
    5. Check convergent diminutives
    6. Check HIGH_COLLISION_NAMES with corroboration
    
    Args:
        token: The input token to check
        has_greek_surname: Whether a Greek surname was detected (for corroboration)
    
    Returns:
        Dict with match details or None if no match
    """
    # Step 1: Normalize token for matching
    normalized = normalize_complete(token)
    original_lower = token.lower()
    
    # Step 2: Direct lookup in FIRST_NAME_INDEX
    if normalized in FIRST_NAME_INDEX:
        canonical = FIRST_NAME_INDEX[normalized]
        confidence = get_first_name_confidence(original_lower, has_greek_surname)
        return {
            'token': token,
            'canonical': canonical,
            'normalized': normalized,
            'confidence': confidence,
            'match_type': 'direct',
            'layer': 'first_name'
        }
    
    # Also try original (some entries may be pre-normalized)
    if original_lower in FIRST_NAME_INDEX:
        canonical = FIRST_NAME_INDEX[original_lower]
        confidence = get_first_name_confidence(original_lower, has_greek_surname)
        return {
            'token': token,
            'canonical': canonical,
            'normalized': normalized,
            'confidence': confidence,
            'match_type': 'direct',
            'layer': 'first_name'
        }
    
    # Step 3: Check DISTINCTIVE_GREEK_SPELLINGS
    if original_lower in DISTINCTIVE_GREEK_SPELLINGS:
        # Find canonical from FIRST_NAME_INDEX
        canonical = FIRST_NAME_INDEX.get(original_lower, original_lower.title())
        return {
            'token': token,
            'canonical': canonical,
            'normalized': normalized,
            'confidence': 0.95,
            'match_type': 'distinctive',
            'layer': 'first_name'
        }
    
    # Step 4: Check regional diagnostic names
    if original_lower in REGIONAL_DIAGNOSTIC_NAMES:
        info = REGIONAL_DIAGNOSTIC_NAMES[original_lower]
        return {
            'token': token,
            'canonical': original_lower.title(),
            'normalized': normalized,
            'confidence': info['confidence'],
            'match_type': 'regional_diagnostic',
            'region': info['region'],
            'exclusive': info['exclusive'],
            'layer': 'first_name'
        }
    
    # Step 5: Check convergent diminutives
    if original_lower in CONVERGENT_DIMINUTIVES:
        candidates = CONVERGENT_DIMINUTIVES[original_lower]
        return {
            'token': token,
            'canonical': candidates,  # List of possible bases
            'normalized': normalized,
            'confidence': 0.50,  # Low confidence due to ambiguity
            'match_type': 'convergent_diminutive',
            'ambiguous': True,
            'layer': 'first_name'
        }
    
    # Step 6: Check HIGH_COLLISION_NAMES
    if original_lower in HIGH_COLLISION_NAMES:
        confidence = 0.80 if has_greek_surname else 0.55
        return {
            'token': token,
            'canonical': original_lower.title(),
            'normalized': normalized,
            'confidence': confidence,
            'match_type': 'high_collision',
            'corroborated': has_greek_surname,
            'layer': 'first_name'
        }
    
    # Step 7: Check diaspora confidence special cases
    if original_lower in DIASPORA_CONFIDENCE:
        confidence = DIASPORA_CONFIDENCE[original_lower]
        # Try to find canonical
        canonical = FIRST_NAME_INDEX.get(original_lower, original_lower.title())
        return {
            'token': token,
            'canonical': canonical,
            'normalized': normalized,
            'confidence': confidence,
            'match_type': 'diaspora',
            'layer': 'first_name'
        }
    
    # No match
    return None
```

---

## 10. Layer 3: Semantic Prefix Detection

**File:** `vip_engine/layer3_prefix.py`

```python
"""
Layer 3: Greek semantic prefix detection.
Prefixes: Papa- (priest), Hatzi- (pilgrim), Kara- (black/brave), Konto- (short)
"""

from typing import Optional, Dict, Any

from .data.prefix_patterns import SEMANTIC_PREFIXES


def check_prefix(token: str) -> Optional[Dict[str, Any]]:
    """
    Check if token starts with a Greek semantic prefix.
    
    Args:
        token: The input token to check
    
    Returns:
        Dict with match details or None if no match
    """
    token_lower = token.lower()
    
    for prefix_name, prefix_data in SEMANTIC_PREFIXES.items():
        variants = prefix_data['variants']
        
        for variant in variants:
            if token_lower.startswith(variant):
                # Extract the remainder after the prefix
                remainder = token_lower[len(variant):]
                
                # Require at least 2 characters after prefix
                if len(remainder) < 2:
                    continue
                
                return {
                    'token': token,
                    'prefix': prefix_name,
                    'variant_matched': variant,
                    'meaning': prefix_data['meaning'],
                    'confidence': prefix_data['confidence'],
                    'remainder': remainder,
                    'layer': 'semantic_prefix'
                }
    
    return None
```

---

## 11. Unicode Pre-filter

**File:** `vip_engine/unicode_prefilter.py`

```python
"""
Unicode pre-filter for Greek character detection.
Provides auto-pass for â‰¥3 consecutive Greek characters.
"""

from typing import Dict, Any

from .config import (
    GREEK_UNICODE_RANGES,
    UNICODE_AUTO_PASS_CONSECUTIVE,
    UNICODE_PARTIAL_BOOST,
    UNICODE_HEAVY_BOOST
)


def is_greek_char(char: str) -> bool:
    """Check if a character is in Greek Unicode range."""
    code_point = ord(char)
    for start, end in GREEK_UNICODE_RANGES:
        if start <= code_point <= end:
            return True
    return False


def count_greek_chars(text: str) -> tuple:
    """
    Count Greek characters and find max consecutive run.
    
    Returns:
        (total_greek, max_consecutive, total_chars)
    """
    total_greek = 0
    max_consecutive = 0
    current_consecutive = 0
    total_chars = 0
    
    for char in text:
        if char.isalpha():
            total_chars += 1
            if is_greek_char(char):
                total_greek += 1
                current_consecutive += 1
                max_consecutive = max(max_consecutive, current_consecutive)
            else:
                current_consecutive = 0
    
    return (total_greek, max_consecutive, total_chars)


def check_greek_unicode(text: str) -> Dict[str, Any]:
    """
    Check for Greek Unicode characters in text.
    
    Detection tiers:
    - â‰¥3 consecutive Greek chars â†’ confidence 1.00 (auto-pass)
    - 1-2 Greek chars (isolated) â†’ confidence boost +0.40
    - >30% Greek chars (scattered) â†’ confidence boost +0.70
    - 0 Greek chars â†’ confidence boost +0.00
    
    Args:
        text: The input text (username or full_name)
    
    Returns:
        Dict with detection results
    """
    total_greek, max_consecutive, total_chars = count_greek_chars(text)
    
    result = {
        'text': text,
        'total_greek_chars': total_greek,
        'max_consecutive': max_consecutive,
        'total_alpha_chars': total_chars,
        'layer': 'unicode_prefilter'
    }
    
    # Tier 1: Auto-pass for â‰¥3 consecutive Greek characters
    if max_consecutive >= UNICODE_AUTO_PASS_CONSECUTIVE:
        result['auto_pass'] = True
        result['confidence'] = 1.00
        result['tier'] = 'consecutive'
        return result
    
    # Calculate Greek ratio
    greek_ratio = total_greek / total_chars if total_chars > 0 else 0.0
    result['greek_ratio'] = greek_ratio
    
    # Tier 2: Heavy boost for >30% Greek characters
    if greek_ratio > 0.30:
        result['auto_pass'] = False
        result['confidence_boost'] = UNICODE_HEAVY_BOOST
        result['tier'] = 'heavy'
        return result
    
    # Tier 3: Partial boost for 1-2 Greek characters
    if total_greek >= 1:
        result['auto_pass'] = False
        result['confidence_boost'] = UNICODE_PARTIAL_BOOST
        result['tier'] = 'partial'
        return result
    
    # Tier 4: No Greek characters
    result['auto_pass'] = False
    result['confidence_boost'] = 0.0
    result['tier'] = 'none'
    return result
```

---

## 12. Aggregator

**File:** `vip_engine/aggregator.py`

```python
"""
Aggregator: Combines signals from all detection layers.
Implements multi-signal boosting and dual interpretation resolution.
"""

from typing import Optional, Dict, Any, List

from .config import (
    GREEK_DETECTION_THRESHOLD,
    PRODUCTION_THRESHOLD,
    MULTI_SIGNAL_BOOST,
    CONFIDENCE_CAP,
    LAYER_WEIGHTS
)


# Known tokens with specific primary interpretations
DUAL_INTERPRETATION_TOKENS = {
    'androulla': {'primary': 'first_name', 'note': 'Cypriot feminine name'},
    'loizou': {'primary': 'surname_suffix', 'note': 'Almost always surname in Cyprus'},
    'georgiou': {'primary': 'surname_suffix', 'note': 'Patronymic, not first name'},
}


def resolve_dual_interpretation(
    layer1_result: Optional[Dict[str, Any]], 
    layer2_result: Optional[Dict[str, Any]], 
    token: str
) -> Optional[Dict[str, Any]]:
    """
    When a token matches both surname suffix AND first name,
    use the higher confidence interpretation.
    
    Args:
        layer1_result: Result from check_surname_suffix()
        layer2_result: Result from check_first_name()
        token: The original token
    
    Returns:
        The winning interpretation with alternative documented
    """
    if not layer1_result or not layer2_result:
        return layer1_result or layer2_result
    
    if layer2_result['confidence'] >= layer1_result['confidence']:
        return {
            **layer2_result,
            'dual_interpretation': True,
            'primary_layer': 'first_name',
            'alternative': {'layer': 'surname_suffix', 'details': layer1_result}
        }
    else:
        return {
            **layer1_result,
            'dual_interpretation': True,
            'primary_layer': 'surname_suffix',
            'alternative': {'layer': 'first_name', 'details': layer2_result}
        }


def calculate_greek_confidence(results: Dict[str, Any]) -> Dict[str, Any]:
    """
    Aggregate confidence scores from all detection layers.
    
    Multi-signal boosting:
    - 1 signal: base confidence
    - 2 signals: max + 0.05
    - 3+ signals: max + 0.10, capped at 0.99
    
    Args:
        results: Dict with keys 'surname_suffix', 'first_name', 'semantic_prefix', 'unicode'
    
    Returns:
        Dict with aggregated detection result
    """
    signals = []
    
    # Collect signals from each layer
    if results.get('surname_suffix'):
        signals.append({
            'layer': 'surname_suffix',
            'confidence': results['surname_suffix']['confidence'],
            'weight': LAYER_WEIGHTS.get('surname_suffix', 1.0),
            'details': results['surname_suffix']
        })
    
    if results.get('first_name'):
        signals.append({
            'layer': 'first_name',
            'confidence': results['first_name']['confidence'],
            'weight': LAYER_WEIGHTS.get('first_name', 0.9),
            'details': results['first_name']
        })
    
    if results.get('semantic_prefix'):
        signals.append({
            'layer': 'semantic_prefix',
            'confidence': results['semantic_prefix']['confidence'],
            'weight': LAYER_WEIGHTS.get('semantic_prefix', 0.7),
            'details': results['semantic_prefix']
        })
    
    # Handle unicode pre-filter (special case)
    unicode_result = results.get('unicode')
    if unicode_result and unicode_result.get('auto_pass'):
        # Auto-pass: return immediately with confidence 1.0
        return {
            'is_greek': True,
            'confidence': 1.00,
            'meets_production_threshold': True,
            'evidence': [{'layer': 'unicode_prefilter', 
                         'confidence': 1.00, 
                         'details': unicode_result}],
            'regional_origin': None,
            'is_cypriot': False
        }
    
    # No signals found
    if not signals:
        # Check if we have a unicode boost
        confidence_boost = 0.0
        if unicode_result:
            confidence_boost = unicode_result.get('confidence_boost', 0.0)
        
        return {
            'is_greek': False,
            'confidence': confidence_boost,
            'meets_production_threshold': False,
            'evidence': [],
            'regional_origin': None,
            'is_cypriot': False
        }
    
    # Calculate base confidence (highest signal)
    base_confidence = max(s['confidence'] for s in signals)
    
    # Apply multi-signal boost
    if len(signals) >= 2:
        boost = MULTI_SIGNAL_BOOST * (len(signals) - 1)
        final_confidence = min(base_confidence + boost, CONFIDENCE_CAP)
    else:
        final_confidence = base_confidence
    
    # Apply unicode boost if present (additive, still capped)
    if unicode_result and unicode_result.get('confidence_boost'):
        final_confidence = min(
            final_confidence + unicode_result['confidence_boost'],
            CONFIDENCE_CAP
        )
    
    # Determine Cypriot status
    is_cypriot = False
    for s in signals:
        if s['details'].get('is_cypriot'):
            is_cypriot = True
            break
    
    # Extract regional origin
    regional_origin = None
    for s in signals:
        if s['details'].get('region'):
            regional_origin = {
                'source': s['layer'],
                'region': s['details']['region']
            }
            break
    
    return {
        'is_greek': final_confidence >= GREEK_DETECTION_THRESHOLD,
        'confidence': round(final_confidence, 2),
        'meets_production_threshold': final_confidence >= PRODUCTION_THRESHOLD,
        'evidence': signals,
        'regional_origin': regional_origin,
        'is_cypriot': is_cypriot
    }
```

---

## 13. Public API

**File:** `vip_engine/__init__.py`

```python
"""
VIP Engine â€” Greek Name Detection for Greeklish Usernames

Usage:
    from vip_engine import detect_greek
    
    result = detect_greek("nikos_papadopoulos")
    print(result.is_greek)       # True
    print(result.confidence)     # 0.99
    print(result.evidence)       # [Evidence(...), Evidence(...)]
"""

from .models import DetectionResult, Evidence, Layer
from .config import PRODUCTION_THRESHOLD, GREEK_DETECTION_THRESHOLD
from .normalizer import normalize_username, normalize_complete
from .layer1_surname import check_surname_suffix
from .layer2_firstname import check_first_name
from .layer3_prefix import check_prefix
from .unicode_prefilter import check_greek_unicode
from .aggregator import calculate_greek_confidence, resolve_dual_interpretation


def detect_greek(username: str) -> DetectionResult:
    """
    Detect if a username belongs to a Greek person.
    
    Pipeline:
    1. Stage 0: Normalize and tokenize username
    2. Unicode pre-filter: Check for Greek characters
    3. Layer 1: Check for surname suffixes
    4. Layer 2: Check for first name matches
    5. Layer 3: Check for semantic prefixes
    6. Aggregate: Combine signals and calculate final confidence
    
    Args:
        username: Instagram username (Latin script: a-z, 0-9, _, .)
    
    Returns:
        DetectionResult with confidence score and evidence
    """
    # Stage 0: Tokenize
    tokens = normalize_username(username)
    
    # Initialize results
    results = {
        'surname_suffix': None,
        'first_name': None,
        'semantic_prefix': None,
        'unicode': None
    }
    
    # Check unicode (on original username)
    results['unicode'] = check_greek_unicode(username)
    
    # Early exit for unicode auto-pass
    if results['unicode'].get('auto_pass'):
        agg = calculate_greek_confidence(results)
        return DetectionResult(
            username=username,
            is_greek=agg['is_greek'],
            confidence=agg['confidence'],
            meets_production_threshold=agg['meets_production_threshold'],
            is_cypriot=agg['is_cypriot'],
            regional_origin=agg['regional_origin'],
            evidence=[Evidence(
                layer=Layer.UNICODE_PREFILTER,
                match='greek_unicode',
                confidence=1.00,
                details=results['unicode']
            )]
        )
    
    # Process each token
    for token in tokens:
        # Layer 1: Surname suffix (on raw token - preserves double consonants)
        if not results['surname_suffix']:
            l1_result = check_surname_suffix(token)
            if l1_result:
                results['surname_suffix'] = l1_result
        
        # Layer 3: Semantic prefix
        if not results['semantic_prefix']:
            l3_result = check_prefix(token)
            if l3_result:
                results['semantic_prefix'] = l3_result
    
    # Determine if we have a surname for corroboration
    has_greek_surname = results['surname_suffix'] is not None
    
    # Layer 2: First name matching (with corroboration context)
    for token in tokens:
        if not results['first_name']:
            l2_result = check_first_name(token, has_greek_surname)
            if l2_result:
                # Check for dual interpretation
                l1_for_token = check_surname_suffix(token) if not results['surname_suffix'] else None
                if l1_for_token and l2_result:
                    resolved = resolve_dual_interpretation(l1_for_token, l2_result, token)
                    if resolved.get('primary_layer') == 'first_name':
                        results['first_name'] = resolved
                    else:
                        results['surname_suffix'] = resolved
                else:
                    results['first_name'] = l2_result
    
    # Aggregate results
    agg = calculate_greek_confidence(results)
    
    # Build evidence list
    evidence = []
    for signal in agg.get('evidence', []):
        evidence.append(Evidence(
            layer=Layer(signal['layer']),
            match=signal['details'].get('suffix') or signal['details'].get('canonical') or signal['details'].get('prefix', 'match'),
            confidence=signal['confidence'],
            details=signal['details']
        ))
    
    return DetectionResult(
        username=username,
        is_greek=agg['is_greek'],
        confidence=agg['confidence'],
        meets_production_threshold=agg['meets_production_threshold'],
        is_cypriot=agg['is_cypriot'],
        regional_origin=agg['regional_origin'],
        evidence=evidence
    )


__all__ = [
    'detect_greek', 
    'DetectionResult', 
    'Evidence', 
    'Layer',
    'PRODUCTION_THRESHOLD', 
    'GREEK_DETECTION_THRESHOLD'
]
```

---

## 14. Confidence Score Matrix (Â±0.00 Tolerance)

### Layer 1: Surname Suffixes

| Pattern | Confidence |
|---------|------------|
| `-opoulos` | 0.95 |
| `-akis` | 0.90 |
| `-iadis` | 0.90 |
| `-oglou` | 0.92 |
| `-idis` | 0.88 |
| `-atos` | 0.88 |
| `-akos` | 0.88 |
| `-eas` | 0.88 |
| `-ousis` | 0.88 |
| `-oullis/-oulla` | 0.85 |
| `-oulis` | 0.85 |
| `-ellis` | 0.85 |
| `-allis` | 0.85 |
| `-oudis` | 0.85 |
| `-tzis` | 0.80 |
| `-ou` (base) | 0.50 |

### Layer 1: Cypriot -ou Boost

| Stem Tier | Boosted Confidence |
|-----------|-------------------|
| Exclusive (loizou, kyprianou, paphiti) | 0.90 |
| Strong (savva, louca, etc.) | 0.75 |
| Weak (georgi, nicola, etc.) | 0.60 |
| Partial (4+ char match) | 0.55 |
| Unknown | 0.50 |

### Layer 2: First Names

| Match Type | Confidence |
|------------|------------|
| DISTINCTIVE_GREEK_SPELLINGS | 0.95 |
| Direct equivalence match | 0.95 |
| Regional exclusive (Manousos, Androulla) | 0.95 |
| Regional strong (Tsambikos, Gerasimos) | 0.90-0.95 |
| Phonetic normalized match | 0.85 |
| HIGH_COLLISION + surname corroboration | 0.80 |
| Anglicized standard | 0.75 |
| Regional moderate (Spyridonâ†’Corfu) | 0.70 |
| Anglicized UK diaspora (Ian) | 0.65 |
| HIGH_COLLISION standalone | 0.55 |
| Anglicized US diaspora (James, Gus) | 0.55-0.60 |
| Anglicized outdated (Bessie) | 0.50 |
| Convergent diminutive | 0.45-0.55 |

### Layer 3: Aggregation

| Scenario | Confidence |
|----------|------------|
| Single signal | Base confidence |
| Two signals | max + 0.05 |
| Three+ signals | max + 0.10 |
| Maximum cap | 0.99 |

---

## 15. Test Requirements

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
| **TOTAL** | **345** | |

### Critical Regression Tests (MUST PASS)

```python
# All must pass - v3.2 fixes
def test_ks_to_x(): assert normalize_complete("aleksis") == "alexis"
def test_gamma_no_double(): assert normalize_complete("yiannis") == "yianis"
def test_gamma_medial(): assert "yiia" not in normalize_complete("kaloyiannis")
def test_androulla(): assert detect_greek("androulla_adventures").confidence >= 0.85
def test_threshold(): assert PRODUCTION_THRESHOLD == 0.60
```

---

## 16. Source of Truth Declaration

**For any conflict, priority order:**

1. **Constitution Articles I-III** (immutable)
2. **This Bootstrap Document v2.0** (consolidated truth for execution)
3. **Test Strategy v1.0** (test case specifications)
4. **Layer specs v3.1/v3.2** (reference if bootstrap unclear)

**Confidence Score Conflicts:** This document's values are authoritative. Â±0.00 tolerance means exact match required.

**Data Structure Conflicts:** This document's complete data structures are authoritative. Do not reference external documents for "full lists."

---

## Execution Checklist

Before each task:
- [ ] Tests pass
- [ ] No network imports
- [ ] Confidence scores exact (Â±0.00)
- [ ] Type hints present
- [ ] Docstrings present

**Start:** VE-001 â†’ VE-002 â†’ VE-003, then follow dependency chain in Â§3.

---

*Document Version: 2.0 | Date: 18 January 2026*
*Consolidates: CLAUDE_CODE_BOOTSTRAP.md v1.0 + CLAUDE_CODE_BOOTSTRAP_PATCH_v1.md*
*Source Truth: Constitution v1.2, Layer 1 v3.1, Layer 2 v3.2, Layer 3 v3.2, Plan v1.1*
