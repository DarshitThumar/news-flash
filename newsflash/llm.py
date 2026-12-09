from __future__ import annotations

import json
import os
from typing import Any

import requests
from openai import OpenAI

from newsflash.models import Article


class LLMService:
    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
        provider: str | None = None,
    ) -> None:
        self.provider = (
            provider
            or os.getenv("LLM_PROVIDER")
            or ("gemini" if os.getenv("GEMINI_API_KEY") else "openai")
        ).lower()
        if self.provider == "gemini":
            self.api_key = api_key or os.getenv("GEMINI_API_KEY", "")
            if not self.api_key:
                raise ValueError("Set GEMINI_API_KEY to enable Gemini features.")
            self.model = model or os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
        elif self.provider == "openai":
            key = api_key or os.getenv("OPENAI_API_KEY", "")
            if not key:
                raise ValueError("Set OPENAI_API_KEY to enable OpenAI features.")
            self.client = OpenAI(api_key=key)
            self.model = model or os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        else:
            raise ValueError("LLM_PROVIDER must be either 'gemini' or 'openai'.")

    def _json_completion(self, system: str, user: str) -> dict[str, Any]:
        if self.provider == "gemini":
            content = self._gemini_completion(system, user)
        else:
            response = self.client.chat.completions.create(
                model=self.model,
                temperature=0,
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
            )
            content = response.choices[0].message.content
        if not content:
            raise ValueError("The LLM returned an empty response.")
        result = json.loads(content)
        if not isinstance(result, dict):
            raise ValueError("The LLM response must be a JSON object.")
        return result

    def _gemini_completion(self, system: str, user: str) -> str:
        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self.model}:generateContent"
        )
        try:
            response = requests.post(
                url,
                params={"key": self.api_key},
                json={
                    "contents": [{"parts": [{"text": f"{system}\n\n{user}"}]}],
                    "generationConfig": {
                        "temperature": 0,
                        "responseMimeType": "application/json",
                    },
                },
                timeout=60,
            )
        except requests.RequestException as error:
            raise RuntimeError(
                f"Gemini API request failed ({type(error).__name__})."
            ) from error
        if not response.ok:
            raise RuntimeError(f"Gemini API returned HTTP {response.status_code}.")
        try:
            payload = response.json()
            parts = payload["candidates"][0]["content"]["parts"]
            content = "".join(part["text"] for part in parts if isinstance(part.get("text"), str))
        except (ValueError, KeyError, IndexError, TypeError) as error:
            raise ValueError("Gemini returned an invalid or empty response.") from error
        if not content:
            raise ValueError("Gemini returned an empty response.")
        return content

    def summarize(self, articles: list[Article]) -> dict[str, Any]:
        if not articles:
            raise ValueError("Select at least one article to summarize.")
        sources = [
            {"id": str(article.article_id or index), "title": article.title, "url": article.url,
             "description": article.description}
            for index, article in enumerate(articles, 1)
        ]
        result = self._json_completion(
            "Summarize only the provided news. Return JSON with keys summary (string), "
            "key_points (array of strings), and sources (array of source IDs). Do not add facts.",
            json.dumps(sources, ensure_ascii=False),
        )
        allowed_ids = {source["id"] for source in sources}
        cited_ids = result.get("sources")
        if (
            not isinstance(cited_ids, list)
            or not cited_ids
            or not all(isinstance(source_id, str) for source_id in cited_ids)
            or not set(cited_ids).issubset(allowed_ids)
        ):
            raise ValueError("Summary cited source IDs that were not provided.")
        if not isinstance(result.get("summary"), str) or not isinstance(
            result.get("key_points"), list
        ):
            raise ValueError("Summary response is missing required structured fields.")
        if not all(isinstance(point, str) for point in result["key_points"]):
            raise ValueError("Summary key points must be strings.")
        result["source_urls"] = [s["url"] for s in sources if s["id"] in cited_ids]
        return result

    def compare_claims(self, pairs: list[tuple[str, str]]) -> list[dict[str, str]]:
        if not pairs:
            return []
        result = self._json_completion(
            "For each numbered pair, classify claim_b relative to claim_a as exactly "
            "entailment, contradiction, or neutral. Return JSON with key predictions, "
            "an array of objects containing pair (integer) and label (string).",
            json.dumps(
                [{"pair": i, "claim_a": left, "claim_b": right}
                 for i, (left, right) in enumerate(pairs)],
                ensure_ascii=False,
            ),
        )
        predictions = result.get("predictions")
        labels = {"entailment", "contradiction", "neutral"}
        if not isinstance(predictions, list) or len(predictions) != len(pairs):
            raise ValueError("LLM did not return one prediction for every claim pair.")
        validated: dict[int, dict[str, str]] = {}
        for item in predictions:
            if (
                not isinstance(item, dict)
                or not isinstance(item.get("pair"), int)
                or item["pair"] < 0
                or item["pair"] >= len(pairs)
                or item.get("label") not in labels
                or item["pair"] in validated
            ):
                raise ValueError("LLM returned an invalid claim-relation label.")
            validated[item["pair"]] = {"label": item["label"]}
        if len(validated) != len(pairs):
            raise ValueError("LLM response omitted one or more claim pair numbers.")
        return [validated[index] for index in range(len(pairs))]
