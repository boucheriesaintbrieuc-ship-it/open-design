import re
import unicodedata

STOP_FR = {"le", "la", "les", "de", "des", "du", "un", "une", "et", "en", "pour", "avec", "au", "aux", "a", "l", "d", "sur", "par"}


def slugify(text: str, max_words: int = 6) -> str:
    t = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    words = [w for w in re.split(r"[^a-z0-9]+", t) if w and w not in STOP_FR]
    out, seen = [], set()
    for w in words:
        if w not in seen:
            out.append(w)
            seen.add(w)
    return "-".join(out[:max_words])
