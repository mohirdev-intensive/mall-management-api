import re

_INTERNATIONAL = re.compile(r'^\+\d{8,15}$')
_UZ_LOCAL = re.compile(r'^\d{9}$')  # 901234567 -> +998901234567


def normalize_phone(raw):
    """Return the phone as +<country code><number>, or None if it is not a valid phone.

    Spaces, dashes and brackets are removed first. A 9-digit number is treated as
    an Uzbekistan number (+998). ASSUMPTION: foreign customers type the full +code.
    """
    if not raw:
        return None
    cleaned = re.sub(r'[\s\-()]', '', str(raw))
    if cleaned.startswith('00'):
        cleaned = '+' + cleaned[2:]
    if _UZ_LOCAL.match(cleaned):
        cleaned = '+998' + cleaned
    return cleaned if _INTERNATIONAL.match(cleaned) else None
