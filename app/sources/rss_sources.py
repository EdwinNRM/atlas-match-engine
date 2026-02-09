import feedparser
import httpx
from typing import List
from app.models import Job

async def fetch_rss_jobs(url: str, source_name: str) -> List[Job]:
    jobs = []
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(url, timeout=10.0)
            feed = feedparser.parse(resp.text)
            for entry in feed.entries:
                jobs.append(Job(
                    id=entry.get("id", entry.link),
                    title=entry.title,
                    company=entry.get("author", "N/A"),
                    url=entry.link,
                    description=entry.get("summary", ""),
                    source=source_name,
                    matched_query="RSS Feed"
                ))
    except Exception as e:
        print(f"Erro RSS {source_name}: {e}")
    return jobs
