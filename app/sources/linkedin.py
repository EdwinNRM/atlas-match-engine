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
            title_tag = card.find("h3", class_="base-search-card__title")
            company_tag = card.find("h4", class_="base-search-card__subtitle")
            link_tag = card.find("a", class_="base-card__full-link")
            logo_img = card.find("img", class_="artdeco-entity-image")
            
            if title_tag and company_tag and link_tag:
                title = title_tag.get_text(strip=True)
                company = company_tag.get_text(strip=True)
                url_link = link_tag["href"].split("?")[0]
                
                # Se o nome da empresa vier vazio ou estranho, usamos fallback
                company = company if company and len(company) > 1 else "Empresa no LinkedIn"
                
                logo_url = str(logo_img["data-delayed-url"]) if logo_img and logo_img.has_attr("data-delayed-url") else None
                
                jobs.append(Job(
                    id=url_link,
                    title=title,
                    company=company,
                    url=url_link,
                    description="",
                    source="LinkedIn",
                    logo=logo_url,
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
            if s.strip():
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
