from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from html import unescape
from urllib.parse import urlsplit, urlunsplit


def clean_text(value: str | None) -> str:
    text = unescape(value or "")
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def normalize_url(value: str | None) -> str:
    url = (value or "").strip()
    if not url:
        return ""
    parts = urlsplit(url)
    return urlunsplit(
        (parts.scheme.lower(), parts.netloc.lower(), parts.path.rstrip("/"), parts.query, "")
    )


def normalize_date(value: str | None) -> str:
    if not value:
        return datetime.now(timezone.utc).isoformat()
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        try:
            parsed = parsedate_to_datetime(value)
        except (TypeError, ValueError, OverflowError):
            return value.strip()
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc).isoformat()


@dataclass(frozen=True)
class Article:
    title: str
    url: str
    published_at: str
    source: str = ""
    description: str = ""
    article_id: int | None = None

    @classmethod
    def create(
        cls,
        title: str | None,
        url: str | None,
        published_at: str | None = None,
        source: str | None = None,
        description: str | None = None,
    ) -> Article:
        cleaned_title = clean_text(title)
        cleaned_url = normalize_url(url)
        if not cleaned_title or not cleaned_url:
            raise ValueError("An article must have a title and URL.")
        return cls(
            title=cleaned_title,
            url=cleaned_url,
            published_at=normalize_date(published_at),
            source=clean_text(source),
            description=clean_text(description),
        )

    @property
    def content_hash(self) -> str:
        return hashlib.sha256(self.url.encode("utf-8")).hexdigest()
