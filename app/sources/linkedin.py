import httpx
import asyncio
from bs4 import BeautifulSoup
from typing import List
from app.models import Job
from app.config import QUERY_CLUSTERS, LOCATIONS, MAX_PAGES

async def fetch_linkedin_batch(client: httpx.AsyncClient, query: str, location: str, start: int) -> List[Job]:
    url = "https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search"
    params = {
        "keywords": query,
        "location": location,
        "f_TPR": "r86400",
        "start": start
    }
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0"}
    
    jobs = []
    try:
        resp = await client.get(url, params=params, headers=headers, timeout=10.0)
        if resp.status_code != 200: return []

        soup = BeautifulSoup(resp.text, "html.parser")
        for card in soup.find_all("li"):
            title = card.find("h3", class_="base-search-card__title")
            company = card.find("h4", class_="base-search-card__subtitle")
            link = card.find("a", class_="base-card__full-link")
            
            if title and company and link:
                clean_url = link["href"].split("?")[0]
                jobs.append(Job(
                    id=clean_url,
                    title=title.get_text(strip=True),
                    company=company.get_text(strip=True),
                    url=clean_url,
                    description="",
                    source="LinkedIn",
                    matched_query=query
                ))
    except Exception as e:
        print(f"Erro LinkedIn {query}: {e}")
    
    return jobs

async def fetch_linkedin_jobs(user_stacks: str = "") -> List[Job]:
    all_jobs_map = {}
    queries = []
    for cluster in QUERY_CLUSTERS.values():
        queries.extend(cluster)
    
    if user_stacks:
        for s in user_stacks.split(","):
            queries.append(f"{s.strip()} developer")

    queries = list(set(queries))[:10]
    
    async with httpx.AsyncClient() as client:
        tasks = []
        for q in queries:
            for loc in LOCATIONS:
                for start in MAX_PAGES:
                    tasks.append(fetch_linkedin_batch(client, q, loc, start))
        
        results = await asyncio.gather(*tasks)
        for job_list in results:
            for job in job_list:
                if job.url not in all_jobs_map:
                    all_jobs_map[job.url] = job
                    
    return list(all_jobs_map.values())
