import feedparser
import httpx
import asyncio
from datetime import datetime
from typing import List, Optional
from app.models import Job, FitLevel

# Headers para simular um navegador real e evitar bloqueios simples
HEADERS = {
    "User-Agent": "AtlasMatchEngine/1.0 (ResumeOS Component)"
}

async def fetch_rss(url: str, source_name: str) -> List[Job]:
    """
    Busca vagas de um feed RSS de forma assíncrona usando httpx + feedparser.
    """
    jobs = []
    print(f"Buscando vagas de {source_name}...")
    
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(url, headers=HEADERS)
            response.raise_for_status()
            content = response.text
            
            # Feedparser não é async, mas o parse de string é rápido.
            # Em produção de alta carga, isso iria para um threadpool.
            feed = feedparser.parse(content)
            
            for entry in feed.entries:
                # Normalização básica de campos comuns RSS
                job = Job(
                    id=entry.get('id', entry.get('link', 'unknown')),
                    title=entry.get('title', 'No Title'),
                    company=entry.get('author', 'Unknown Company'), # RSS author muitas vezes é a empresa
                    url=entry.get('link', ''),
                    description=entry.get('summary', '') or entry.get('description', ''),
                    source=source_name,
                    published_date=datetime(*entry.published_parsed[:6]) if hasattr(entry, 'published_parsed') and entry.published_parsed else datetime.now(),
                    tags=[tag.term for tag in entry.tags] if hasattr(entry, 'tags') else [],
                    score=0,
                    fit_level=FitLevel.LOW,
                    match_reason=[]
                )
                jobs.append(job)
                
    except Exception as e:
        print(f"Erro ao buscar {source_name}: {e}")
        
    return jobs

async def fetch_remoteok_api() -> List[Job]:
    """
    Busca vagas da API pública do RemoteOK.
    Nota: RemoteOK pode ter rate limits estritos. Implementação defensiva.
    """
    url = "https://remoteok.com/api"
    jobs = []
    print("Buscando vagas de RemoteOK API...")
    
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(url, headers=HEADERS)
            if response.status_code == 200:
                data = response.json()
                # O primeiro item da lista do RemoteOK é metadata legal, ignorar.
                for item in data[1:]:
                    if not isinstance(item, dict): continue
                    
                    description = item.get('description', '')
                    title = item.get('position', 'No Title')
                    tags = item.get('tags', [])
                    
                    job = Job(
                        id=str(item.get('id', item.get('url'))),
                        title=title,
                        company=item.get('company', 'Unknown'),
                        url=item.get('url', ''),
                        description=description,
                        source="RemoteOK",
                        published_date=datetime.fromisoformat(str(item.get('date')).replace('Z', '+00:00')) if item.get('date') else datetime.now(),
                        tags=tags,
                        score=0,
                        fit_level=FitLevel.LOW,
                        match_reason=[]
                    )
                    jobs.append(job)
    except Exception as e:
        print(f"Erro ao buscar RemoteOK (API pública pode estar instável): {e}")

    return jobs

async def fetch_jobs() -> List[Job]:
    """Orquestra a coleta de todas as fontes."""
    
    rss_sources = [
        ("https://weworkremotely.com/categories/remote-programming-jobs.rss", "WeWorkRemotely"),
        ("https://stackoverflow.com/jobs/feed", "StackOverflow") 
    ]
    
    tasks = [fetch_rss(url, name) for url, name in rss_sources]
    # Adiciona a task da API RemoteOK
    tasks.append(fetch_remoteok_api())
    
    results = await asyncio.gather(*tasks)
    
    # Flatten list of lists
    all_jobs = [job for sublist in results for job in sublist]
    print(f"Total de vagas encontradas: {len(all_jobs)}")
    
    return all_jobs
