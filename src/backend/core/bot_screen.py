"""What one bot message looks like, without any Telegram code, so screens are easy to test."""

from dataclasses import dataclass, field
from urllib.parse import urlsplit

from django.conf import settings

from .bot_texts import t

MAX_TEXT = 4000  # Telegram allows 4096 characters
PAGE_SIZE = 8


@dataclass
class Button:
    label: str
    data: str = ''  # callback data, at most 64 bytes
    url: str = ''


@dataclass
class Screen:
    text: str
    rows: list = field(default_factory=list)

    def __post_init__(self):
        if len(self.text) > MAX_TEXT:
            self.text = self.text[:MAX_TEXT] + '…'


def site_row(path, lang):
    """A button that opens the same page on the website, or nothing.

    Telegram refuses localhost links, so the button appears only when the site has a public https address.
    """
    parts = urlsplit(settings.FRONTEND_URL)
    if parts.scheme != 'https' or parts.hostname in (None, 'localhost', '127.0.0.1'):
        return []
    url = f"{settings.FRONTEND_URL.rstrip('/')}{path}{'&' if '?' in path else '?'}lang={lang}"
    return [[Button(t('open_site', lang), url=url)]]


def pager(prefix, page, total):
    """Previous / next buttons for callback data '<prefix>:<page>'."""
    row = []
    if page > 0:
        row.append(Button('◀️', f'{prefix}:{page - 1}'))
    if (page + 1) * PAGE_SIZE < total:
        row.append(Button('▶️', f'{prefix}:{page + 1}'))
    return [row] if row else []
