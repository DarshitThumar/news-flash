from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterable, Iterator

from newsflash.models import Article


class NewsStore:
    def __init__(self, database_path: str | Path) -> None:
        self.database_path = str(database_path)
        if self.database_path != ":memory:":
            Path(self.database_path).parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS articles (
                    id INTEGER PRIMARY KEY,
                    title TEXT NOT NULL,
                    url TEXT NOT NULL UNIQUE,
                    published_at TEXT NOT NULL,
                    source TEXT NOT NULL DEFAULT '',
                    description TEXT NOT NULL DEFAULT '',
                    embedding TEXT
                )
                """
            )

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(self.database_path)
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def add_articles(self, articles: Iterable[Article]) -> int:
        inserted = 0
        with self._connect() as connection:
            for article in articles:
                cursor = connection.execute(
                    """
                    INSERT OR IGNORE INTO articles
                        (title, url, published_at, source, description)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        article.title,
                        article.url,
                        article.published_at,
                        article.source,
                        article.description,
                    ),
                )
                inserted += cursor.rowcount
        return inserted

    def list_articles(self, limit: int = 100) -> list[Article]:
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT id, title, url, published_at, source, description
                FROM articles ORDER BY published_at DESC, id DESC LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [
            Article(
                article_id=row[0],
                title=row[1],
                url=row[2],
                published_at=row[3],
                source=row[4],
                description=row[5],
            )
            for row in rows
        ]

    def save_embeddings(self, embeddings: dict[int, list[float]]) -> None:
        with self._connect() as connection:
            connection.executemany(
                "UPDATE articles SET embedding = ? WHERE id = ?",
                [(json.dumps(vector), article_id) for article_id, vector in embeddings.items()],
            )

    def get_embeddings(self, article_ids: Iterable[int]) -> dict[int, list[float]]:
        ids = list(article_ids)
        if not ids:
            return {}
        placeholders = ",".join("?" for _ in ids)
        with self._connect() as connection:
            rows = connection.execute(
                f"SELECT id, embedding FROM articles WHERE id IN ({placeholders})",
                ids,
            ).fetchall()
        return {row[0]: json.loads(row[1]) for row in rows if row[1]}
