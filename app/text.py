"""Text helpers for Arabic input: digits and spelling variants."""
import re

# Arabic-Indic (٠-٩) and Eastern Arabic-Indic (۰-۹) digits -> 0-9
_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")
# Vowel marks (tashkeel), superscript alef and tatweel (the stretching line)
_MARKS = re.compile("[ً-ٰٟـ]")
# Letters that people spell interchangeably
_LETTERS = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ى": "ي", "ة": "ه", "ؤ": "و", "ئ": "ي"})


def normalize_digits(text):
    """Turn Arabic-Indic digits into 0-9 so IDs, dates and amounts match other systems."""
    return str(text).translate(_DIGITS)


def normalize_arabic(text):
    """Lower-case, strip vowel marks, and unify alef, ya and ta marbuta variants for searching."""
    text = _MARKS.sub("", normalize_digits(text))
    return text.translate(_LETTERS).casefold().strip()
