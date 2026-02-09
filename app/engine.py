import json
import asyncio
from typing import List, Optional
from app.models import Job, UserProfile
from app.sources.linkedin import fetch_linkedin_jobs
from app.sources.rss_sources import fetch_rss_jobs
from app.filters import calculate_score
from app.config import DATA_FILE_PATH, KEYWORD_WEIGHTS
from pathlib import Path

class AtlasEngine:
    def __init__(self):
        self.profile: Optional[UserProfile] = None
        self.processed_jobs: List[Job] = []

    def update_profile(self, profile: UserProfile):
        self.profile = profile
        weights = {s.strip().lower(): 25 for s in profile.stacks.split(",") if s.strip()}
        weights.update({k.strip().lower(): 15 for k in profile.keywords.split(",") if k.strip()})
        self.profile.active_weights = weights

    async def run_pipeline(self):
        print("Executando Atlas Query Engine...")
        user_stacks = self.profile.stacks if self.profile else ""
        
        tasks = [
            fetch_linkedin_jobs(user_stacks),
            fetch_rss_jobs("https://remoteok.com/remote-jobs.rss", "RemoteOK"),
            fetch_rss_jobs("https://www.nerdin.com.br/rss", "Nerdin")
        ]
        
        results = await asyncio.gather(*tasks)
        all_raw_jobs = [j for sub in results for j in sub]
        
        weights = self.profile.active_weights if self.profile else KEYWORD_WEIGHTS
        final_jobs = []
        
        for job in all_raw_jobs:
            score, fit_level, keywords = calculate_score(job, weights)
            job.score = score
            job.fit_level = fit_level
            job.matched_keywords = keywords
            if score > 0:
                final_jobs.append(job)
                
        self.processed_jobs = sorted(final_jobs, key=lambda x: x.score, reverse=True)
        self.save_jobs()

    def save_jobs(self):
        path = Path(DATA_FILE_PATH)
        path.parent.mkdir(parents=True, exist_ok=True)
        data = [job.model_dump(mode='json') for job in self.processed_jobs]
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def load_jobs(self) -> List[Job]:
        path = Path(DATA_FILE_PATH)
        if not path.exists(): return []
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return [Job(**item) for item in data]
