from __future__ import annotations

import csv
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from newsflash.analysis import PROFILES, headline_embeddings, rank_for_profile, similarity_matrix
from newsflash.emailer import run_logged_email
from newsflash.llm import LLMService
from newsflash.models import Article
from newsflash.sources import NewsDataClient, fetch_rss
from newsflash.storage import NewsStore
from newsflash.workflow import build_workflow


class NewsFlashTests(unittest.TestCase):
    def test_article_fields_are_cleaned_and_url_normalized(self) -> None:
        article = Article.create(
            "<b>  Clean&nbsp; headline </b>",
            "HTTPS://Example.COM/story/#section",
            "Wed, 01 Jan 2025 10:00:00 GMT",
        )
        self.assertEqual(article.title, "Clean headline")
        self.assertEqual(article.url, "https://example.com/story")
        self.assertTrue(article.published_at.endswith("+00:00"))

    def test_database_is_persistent_and_deduplicates_urls(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "articles.db"
            first = NewsStore(path)
            article = Article.create("Headline", "https://example.com/a")
            self.assertEqual(first.add_articles([article, article]), 1)
            second = NewsStore(path)
            self.assertEqual(len(second.list_articles()), 1)

    def test_embeddings_similarity_and_profile_ranking(self) -> None:
        articles = [
            Article.create("AI technology company launches new chip", "https://x.test/1"),
            Article.create("Technology firm reveals an artificial intelligence chip", "https://x.test/2"),
            Article.create("Rain forecast expected across the region", "https://x.test/3"),
        ]
        vectors = headline_embeddings(articles)
        matrix = similarity_matrix(vectors)
        self.assertEqual(len(vectors), 3)
        self.assertEqual(len(matrix), 3)
        self.assertGreater(matrix[0][1], matrix[0][2])
        self.assertEqual(rank_for_profile(articles, PROFILES[0])[0][0], articles[0])

    def test_missing_newsdata_key_fails_explicitly(self) -> None:
        with self.assertRaisesRegex(ValueError, "NEWSDATA_API_KEY"):
            NewsDataClient("")

    def test_newsdata_empty_results_are_a_valid_empty_feed(self) -> None:
        response = type(
            "Response",
            (),
            {
                "raise_for_status": lambda self: None,
                "json": lambda self: {"status": "success", "results": []},
            },
        )()
        with patch("newsflash.sources.requests.get", return_value=response):
            self.assertEqual(NewsDataClient("test-key").fetch(), [])

    def test_newsdata_unavailable_feed_error_is_propagated(self) -> None:
        with patch(
            "newsflash.sources.requests.get",
            side_effect=ConnectionError("feed unavailable"),
        ):
            with self.assertRaisesRegex(ConnectionError, "feed unavailable"):
                NewsDataClient("test-key").fetch()

    def test_unavailable_rss_feed_error_is_propagated(self) -> None:
        with patch(
            "newsflash.sources.requests.get",
            side_effect=ConnectionError("RSS unavailable"),
        ):
            with self.assertRaisesRegex(ConnectionError, "RSS unavailable"):
                fetch_rss("https://example.com/feed.xml")

    def test_newsdata_fetches_multiple_pages_for_twenty_headlines(self) -> None:
        class Response:
            def __init__(self, payload):
                self.payload = payload

            def raise_for_status(self):
                return None

            def json(self):
                return self.payload

        pages = [
            Response(
                {
                    "status": "success",
                    "results": [
                        {"title": f"Headline {i}", "link": f"https://example.com/{i}"}
                        for i in range(10)
                    ],
                    "nextPage": "next-token",
                }
            ),
            Response(
                {
                    "status": "success",
                    "results": [
                        {"title": f"Headline {i}", "link": f"https://example.com/{i}"}
                        for i in range(10, 20)
                    ],
                }
            ),
        ]
        with patch("newsflash.sources.requests.get", side_effect=pages) as get:
            articles = NewsDataClient("test-key").fetch(limit=20)
        self.assertEqual(len(articles), 20)
        self.assertEqual(get.call_args_list[1].kwargs["params"]["page"], "next-token")

    def test_database_error_is_not_silently_ignored(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            file_path = Path(folder) / "not-a-directory"
            file_path.write_text("x", encoding="utf-8")
            with self.assertRaises(Exception):
                NewsStore(file_path / "articles.db")

    def test_missing_llm_key_fails_explicitly(self) -> None:
        with patch.dict(os.environ, {"LLM_PROVIDER": "gemini"}, clear=True):
            with self.assertRaisesRegex(ValueError, "GEMINI_API_KEY"):
                LLMService()

    def test_gemini_json_completion_uses_gemini_api(self) -> None:
        class Response:
            ok = True
            status_code = 200

            def json(self):
                return {
                    "candidates": [
                        {"content": {"parts": [{"text": '{"summary":"grounded"}'}]}}
                    ]
                }

        service = LLMService(api_key="test-key", provider="gemini")
        with patch("newsflash.llm.requests.post", return_value=Response()) as post:
            result = service._json_completion("system", "user")
        self.assertEqual(result, {"summary": "grounded"})
        self.assertIn("generateContent", post.call_args.args[0])
        self.assertEqual(post.call_args.kwargs["params"], {"key": "test-key"})

    def test_gemini_api_error_does_not_expose_the_api_key(self) -> None:
        class Response:
            ok = False
            status_code = 401

        service = LLMService(api_key="secret-test-key", provider="gemini")
        with patch("newsflash.llm.requests.post", return_value=Response()):
            with self.assertRaisesRegex(RuntimeError, "HTTP 401") as error:
                service._gemini_completion("system", "user")
        self.assertNotIn("secret-test-key", str(error.exception))

    def test_workflow_skips_analysis_for_empty_feed_and_skips_optional_summary(self) -> None:
        calls: list[str] = []
        graph = build_workflow(
            lambda query: [],
            lambda articles: calls.append("analyze"),
            lambda articles: calls.append("summarize"),
        )
        result = graph.invoke({"query": "empty", "summarize": True})
        self.assertEqual(result["articles"], [])
        self.assertEqual(calls, [])

        one = Article.create("Headline", "https://example.com/1")
        graph = build_workflow(
            lambda query: [one],
            lambda articles: calls.append("analyze") or {"count": len(articles)},
            lambda articles: calls.append("summarize") or {"summary": "done"},
        )
        result = graph.invoke({"query": "news", "summarize": False})
        self.assertEqual(result["analysis"], {"count": 1})
        self.assertEqual(calls, ["analyze"])

    def test_failure_is_logged_and_reraised_for_email_simulation(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            log_path = Path(folder) / "email.jsonl"
            with patch.dict(os.environ, {"EMAIL_LOG_PATH": str(log_path)}, clear=True):
                with self.assertRaisesRegex(ValueError, "Missing email settings"):
                    run_logged_email()
            self.assertIn('"status": "failed"', log_path.read_text(encoding="utf-8"))

    def test_fixture_has_twenty_manually_labeled_claim_pairs(self) -> None:
        with Path("data/claim_pairs.csv").open(encoding="utf-8", newline="") as file:
            rows = list(csv.DictReader(file))
        self.assertEqual(len(rows), 20)
        self.assertEqual(
            {row["label"] for row in rows},
            {"entailment", "contradiction", "neutral"},
        )

    def test_manual_article_pair_fixture_covers_related_and_unrelated(self) -> None:
        with Path("data/manual_article_pairs.csv").open(
            encoding="utf-8", newline=""
        ) as file:
            rows = list(csv.DictReader(file))
        self.assertTrue(rows)
        self.assertEqual({row["label"] for row in rows}, {"related", "unrelated"})


if __name__ == "__main__":
    unittest.main()
