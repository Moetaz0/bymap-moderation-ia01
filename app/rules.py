import re

CONTACT = re.compile(r"\[PHONE\]|\[URL\]|https?://|www\.|(?<!\d)(?:\+?216[ .]?)?\d{2}[ .]?\d{3}[ .]?\d{3}(?!\d)", re.I)

REQUEST = re.compile(
    r"envoy|versez|virement|mandat|\bd17\b|payez|r[ée]glez|mot de passe|\botp\b|num[ée]ro de carte|"
    r"ab3ath|khalles|el code|numero el carte|"
    r"ابعث|أرسل|خلص|حوالة|كلمة السر|رمز التحقق|الكود|رقم بطاقتك",
    re.I,
)


def apply_rules(text: str):
    """Return a decision, or None to pass the text on to the model."""
    if CONTACT.search(text) and REQUEST.search(text):
        return {"label": "scam_or_fraud", "score": 0.95, "step": "rules",
                "reason": "money or code request + phone number or link",
                "needs_review": False}
    return None
