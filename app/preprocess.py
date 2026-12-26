"""Text cleaning shared by training and inference."""
import re
import unicodedata

EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
URL = re.compile(r"(?:https?://|www\.)\S+", re.I)
PHONE = re.compile(r"(?<!\d)(?:\+?216[ .-]?)?\d{2}[ .-]?\d{3}[ .-]?\d{3}(?!\d)")
ALIASES = {"[NUM]": "[PHONE]", "[LINK]": "[URL]"}  # dataset uses [PHONE] and [URL]


def preprocess(text: str) -> str:
    text = unicodedata.normalize("NFC", text)
    for old, new in ALIASES.items():
        text = text.replace(old, new)
    text = EMAIL.sub("[EMAIL]", text)
    text = URL.sub("[URL]", text)
    text = PHONE.sub("[PHONE]", text)
    return " ".join(text.split())


DERJA = {"w", "el", "fi", "mta3", "bech", "ya", "rabi", "barcha", "chnowa",
         "behi", "taw", "ma", "3la", "lel", "mte3i"}


def detect_script(text: str) -> str:
    """Rough heuristic: ar, arabizi or fr (English falls into the last two)."""
    text = re.sub(r"\[[A-Z]+\]", " ", text).lower()
    arabic = len(re.findall(r"[\u0600-\u06FF]", text))
    latin = len(re.findall(r"[a-zà-ÿ]", text))
    if arabic > latin:
        return "ar"
    words = re.findall(r"\w+", text)
    digit_letters = any(re.search(r"[a-z][23579]|[23579][a-z]{2}", w) for w in words)
    return "arabizi" if digit_letters or len(DERJA & set(words)) >= 1 else "fr"
