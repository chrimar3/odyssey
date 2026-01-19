"""
Greek surname suffix patterns.
CRITICAL: Order is longest-first, -ou MUST be last.
"""

SUFFIX_PATTERNS = [
    # LENGTH 7+
    (r"opoul(os|ou|oylos|oulos|o)$", "-opoulos", "Peloponnese", 0.95),
    # LENGTH 6
    (r"oull(is|i|a|ou|hs)$", "-oullis/-oulla", "Cyprus", 0.85),
    # LENGTH 5
    (r"i?ad(is|es|ou|hs)$", "-iadis", "Pontus/N.Greece", 0.90),
    (r"ogl(ou|u|oy|hlu)$", "-oglou", "Asia Minor", 0.92),
    (r"oul(is|i|hs)$", "-oulis", "Thessaly", 0.85),
    (r"oud(is|as|a|hs)$", "-oudis", "Thrace/Macedonia", 0.85),
    (r"ous(is|i|sis)$", "-ousis", "Chios", 0.88),
    (r"ell(is|i)$", "-ellis", "Lesbos/Dodecanese", 0.85),
    (r"all(is|i)$", "-allis", "Dodecanese", 0.85),
    # LENGTH 4
    (r"id(is|es|ou|hs|eis|ydis|edis)$", "-idis", "Pontus/N.Greece", 0.88),
    (r"ak(is|i|hs)$", "-akis", "Crete/Cyclades", 0.90),
    (r"ak(os|ou)$", "-akos", "Mani (Laconia)", 0.88),
    (r"at(os|ou)$", "-atos", "Ionian Islands", 0.88),
    (r"tz(is|es|hs|i|djis)$", "-tzis", "Occupational", 0.80),
    # LENGTH 3
    (r"e(as|a)$", "-eas", "Mani (Messinia)", 0.88),
    # LENGTH 2 - MUST BE LAST
    (r"ou$", "-ou", "Cyprus/Feminine", 0.50),
]

CYPRIOT_EXCLUSIVE_STEMS = {"loizou", "kyprianou", "paphiti"}

CYPRIOT_STRONG_STEMS = {
    "savva",
    "louca",
    "neophyt",
    "kypria",
    "prodrom",
    "clerid",
    "polycarp",
    "chrysostom",
}

CYPRIOT_WEAK_STEMS = {
    "georgi",
    "ioann",
    "christ",
    "constant",
    "nicola",
    "dimitri",
    "mihail",
    "andrea",
    "petro",
    "pavlo",
    "panagi",
    "evangel",
    "theodo",
    "anastas",
    "vasili",
    "stavro",
    "sotiri",
    "antoni",
    "gregori",
    "nikola",
    "alexand",
    "charalamb",
    "stylia",
    "kyriac",
    "yiorgi",
    "giorgi",
    "christo",
    "marko",
    "lambro",
    "eleftheri",
    "nichola",
    "costant",
    "michail",
    "demetr",
    "yianni",
}

ENGLISH_FALSE_POSITIVES = {
    "-ellis": {"ellis", "nellis", "willis"},
    "-allis": {"wallis", "tallis", "callis"},
}
