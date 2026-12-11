import os
import requests
import json

from datetime import datetime, timezone
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

API_KEY = os.getenv("GNEWS_API_KEY")


BASE_URL = "https://gnews.io/api/v4/search"

def fetch_news(keyword="technology", max_articles=10):
    if not API_KEY:
        raise ValueError(
            "GNEWS_API_KEY not found. Check your .env file."
        )
        
    # API request parameters
    params = {
        "q": keyword,
        "lang": "en",
        "country": "in",
        "max": max_articles,
        "sortby": "publishedAt",
        "apikey": API_KEY
    }
    
    try:
        response = requests.get(
            BASE_URL,
            params=params,
            timeout=10
        )
        
        response.raise_for_status()
        
        data = response.json()
        
        raw_articles = data.get("articles", [])
        
        articles = []
        
        for article in raw_articles:
            source = article.get("source") or {}
            
            news = {
                "title": article.get("title"),
                "description": article.get("description"),
                "content": article.get("content"),
                "url": article.get("url"),
                "image": article.get("image"),
                "published_at": article.get("publishedAt"),
                "source": source.get("name"),
                "source_url": source.get("url"),
                "keyword": keyword,
                "collected_at": datetime.now(
                    timezone.utc
                ).isoformat()
            }
            
            articles.append(news)
            
        print(f"Total articles fetched: {len(articles)}")
        
        return articles
    
    except requests.exceptions.HTTPError as error:
        print("HTTP error:", error)
        print("API response:", response.text)
        return []
    
    except requests.exceptions.RequestException as error:
        print("Request error:", error)
        return []
    
    except ValueError as error:
        print("Invalid response or configuration:", error)
        return []
    
    
def save_raw_news(articles):
    output_dir = Path("data")
    raw_dir = output_dir / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)
    
    file_path = raw_dir / "news.json"
    
    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(
            articles,
            file,
            indent=4,
            ensure_ascii=False
        )
        
    print(f"News saved successfully: {file_path}")
    
if __name__ == '__main__':
    news_articles = fetch_news(
        keyword="artificial intelligence",
        max_articles=10
    )
    
    if news_articles:
        save_news_json(news_articles)
        
        print("\nFirst article:")
        print(json.dumps(
            news_articles[0],
            indent=4,
            ensure_ascii=False
        ))