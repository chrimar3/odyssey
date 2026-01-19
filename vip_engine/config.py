"""
VIP Engine configuration constants.
Per Constitution Article III: ±0.00 tolerance on all confidence values.
"""

# Thresholds
GREEK_DETECTION_THRESHOLD = 0.50
PRODUCTION_THRESHOLD = 0.60
CONFIDENCE_CAP = 0.99
MULTI_SIGNAL_BOOST = 0.05

# Layer Weights
LAYER_WEIGHTS = {
    "surname_suffix": 1.0,
    "first_name": 0.9,
    "semantic_prefix": 0.7,
}

# Stem Length
MIN_STEM_LENGTH_DEFAULT = 2
MIN_STEM_LENGTH_HIGH_RISK = 3  # -ellis, -allis, -eas, -ou

# Cypriot Boost Values (±0.00 tolerance)
CYPRIOT_BOOST_VALUES = {
    "exclusive": 0.90,
    "strong": 0.75,
    "weak": 0.60,
    "partial": 0.55,
    "unknown": 0.50,
}

# Unicode Detection
GREEK_UNICODE_RANGES = [(0x0370, 0x03FF), (0x1F00, 0x1FFF)]
UNICODE_AUTO_PASS_CONSECUTIVE = 3
UNICODE_PARTIAL_BOOST = 0.40
UNICODE_HEAVY_BOOST = 0.70
