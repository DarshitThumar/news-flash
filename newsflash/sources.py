from __future__ import annotations

from typing import Any

import feedparser
import requests

from newsflash.models import Article


class NewsDataClient:
    endpoint = "https://newsdata.io/api/1/latest"

    def __init__(self, api_key: str, timeout: int = 20) -> None:
        if not api_key.strip():
            raise ValueError("Set NEWSDATA_API_KEY before requesting NewsData.io.")
        self.api_key = api_key
        self.timeout = timeout

    def fetch(self, query: str = "", language: str = "en", limit: int = 20) -> list[Article]:
        params: dict[str, Any] = {
            "apikey": self.api_key,
            "language": language,
            "size": min(max(limit, 1), 10),
        }
        if query.strip():
            params["q"] = query.strip()
        articles: list[Article] = []
        seen_urls: set[str] = set()
        while len(articles) < limit:
            response = requests.get(self.endpoint, params=params, timeout=self.timeout)
            response.raise_for_status()
            payload = response.json()
            if payload.get("status") == "error":
                result = payload.get("results")
                message = result.get("message") if isinstance(result, dict) else result
                raise RuntimeError(message or "NewsData.io request failed.")
            results = payload.get("results")
            if not isinstance(results, list):
                raise ValueError("NewsData.io response did not contain a results list.")
            for item in results:
                if not isinstance(item, dict):
                    continue
                title = item.get("title")
                url = item.get("link")
                if not title or not url:
                    continue
                article = Article.create(
                    title=title,
                    url=url,
                    published_at=item.get("pubDate"),
                    source=item.get("source_name") or item.get("source_id"),
                    description=item.get("description") or item.get("content"),
                )
                if article.url not in seen_urls:
                    seen_urls.add(article.url)
                    articles.append(article)
                if len(articles) >= limit:
                    break
            next_page = payload.get("nextPage")
            if not next_page or len(articles) >= limit:
                break
            params["page"] = next_page
        return articles


def fetch_rss(url: str, timeout: int = 20) -> list[Article]:
    request = requests.get(url, timeout=timeout)
    request.raise_for_status()
    parsed = feedparser.parse(request.content)
    if parsed.bozo and not parsed.entries:
        raise ValueError(f"Unable to parse RSS feed: {parsed.bozo_exception}")
    articles: list[Article] = []
    for entry in parsed.entries:
        link = entry.get("link")
        title = entry.get("title")
        if not link or not title:
            continue
        published = entry.get("published") or entry.get("updated")
        articles.append(
            Article.create(
                title=title,
                url=link,
                published_at=published,
                source=parsed.feed.get("title", url),
                description=entry.get("summary", ""),
            )
        )
    return articles
