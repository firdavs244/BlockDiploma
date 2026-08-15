"""Uzbek Cyrillic <-> Latin transliteration utilities."""

# Mapping from Uzbek Cyrillic to Latin
_CYR_TO_LAT: dict[str, str] = {
    "А": "A", "а": "a",
    "Б": "B", "б": "b",
    "В": "V", "в": "v",
    "Г": "G", "г": "g",
    "Д": "D", "д": "d",
    "Е": "E", "е": "e",
    "Ё": "Yo", "ё": "yo",
    "Ж": "J", "ж": "j",
    "З": "Z", "з": "z",
    "И": "I", "и": "i",
    "Й": "Y", "й": "y",
    "К": "K", "к": "k",
    "Л": "L", "л": "l",
    "М": "M", "м": "m",
    "Н": "N", "н": "n",
    "О": "O", "о": "o",
    "П": "P", "п": "p",
    "Р": "R", "р": "r",
    "С": "S", "с": "s",
    "Т": "T", "т": "t",
    "У": "U", "у": "u",
    "Ф": "F", "ф": "f",
    "Х": "X", "х": "x",
    "Ц": "Ts", "ц": "ts",
    "Ч": "Ch", "ч": "ch",
    "Ш": "Sh", "ш": "sh",
    "Ъ": "'", "ъ": "'",
    "Ь": "", "ь": "",
    "Э": "E", "э": "e",
    "Ю": "Yu", "ю": "yu",
    "Я": "Ya", "я": "ya",
    "Ў": "O'", "ў": "o'",
    "Қ": "Q", "қ": "q",
    "Ғ": "G'", "ғ": "g'",
    "Ҳ": "H", "ҳ": "h",
}

# Mapping from Latin to Cyrillic (digraphs first for correct matching)
_LAT_TO_CYR: list[tuple[str, str]] = [
    ("Yo", "Ё"), ("yo", "ё"),
    ("Yu", "Ю"), ("yu", "ю"),
    ("Ya", "Я"), ("ya", "я"),
    ("Sh", "Ш"), ("sh", "ш"),
    ("Ch", "Ч"), ("ch", "ч"),
    ("Ts", "Ц"), ("ts", "ц"),
    ("O'", "Ў"), ("o'", "ў"),
    ("G'", "Ғ"), ("g'", "ғ"),
    ("O`", "Ў"), ("o`", "ў"),
    ("G`", "Ғ"), ("g`", "ғ"),
    ("A", "А"), ("a", "а"),
    ("B", "Б"), ("b", "б"),
    ("D", "Д"), ("d", "д"),
    ("E", "Е"), ("e", "е"),
    ("F", "Ф"), ("f", "ф"),
    ("G", "Г"), ("g", "г"),
    ("H", "Ҳ"), ("h", "ҳ"),
    ("I", "И"), ("i", "и"),
    ("J", "Ж"), ("j", "ж"),
    ("K", "К"), ("k", "к"),
    ("L", "Л"), ("l", "л"),
    ("M", "М"), ("m", "м"),
    ("N", "Н"), ("n", "н"),
    ("O", "О"), ("o", "о"),
    ("P", "П"), ("p", "п"),
    ("Q", "Қ"), ("q", "қ"),
    ("R", "Р"), ("r", "р"),
    ("S", "С"), ("s", "с"),
    ("T", "Т"), ("t", "т"),
    ("U", "У"), ("u", "у"),
    ("V", "В"), ("v", "в"),
    ("X", "Х"), ("x", "х"),
    ("Y", "Й"), ("y", "й"),
    ("Z", "З"), ("z", "з"),
    ("'", "ъ"),
]


def cyrillic_to_latin(text: str) -> str:
    """Convert Uzbek Cyrillic text to Latin."""
    result: list[str] = []
    for ch in text:
        result.append(_CYR_TO_LAT.get(ch, ch))
    return "".join(result)


def latin_to_cyrillic(text: str) -> str:
    """Convert Uzbek Latin text to Cyrillic."""
    result: list[str] = []
    i = 0
    while i < len(text):
        matched = False
        # Try digraphs (2-char) first
        if i + 1 < len(text):
            pair = text[i : i + 2]
            for lat, cyr in _LAT_TO_CYR:
                if len(lat) == 2 and pair == lat:
                    result.append(cyr)
                    i += 2
                    matched = True
                    break
        if not matched:
            ch = text[i]
            for lat, cyr in _LAT_TO_CYR:
                if len(lat) == 1 and ch == lat:
                    result.append(cyr)
                    matched = True
                    break
            if not matched:
                result.append(ch)
            i += 1
    return "".join(result)


def get_transliterated_variants(text: str) -> list[str]:
    """Return list of transliterated variants for search queries."""
    variants = [text]
    lat = cyrillic_to_latin(text)
    cyr = latin_to_cyrillic(text)
    if lat != text:
        variants.append(lat)
    if cyr != text:
        variants.append(cyr)
    return variants
