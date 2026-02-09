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
                # Garante que campos sejam strings e não listas ou None
                title = str(entry.get("title", "Vaga Sem Título"))
                company_name = str(entry.get("author") or entry.get("company_name") or entry.get("publisher") or "Empresa Remota")
                link = str(entry.get("link", ""))
                job_id = str(entry.get("id", link))
                description = str(entry.get("summary", "") or entry.get("description", ""))
                
                jobs.append(Job(
                    id=job_id,
                    title=title,
                    company=company_name,
                    url=link,
                    description=description,
                    source=source_name,
                    matched_query="RSS Feed"
                ))
    except Exception as e:
        print(f"Erro RSS {source_name}: {e}")
    return jobs
