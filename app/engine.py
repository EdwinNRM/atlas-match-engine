import json
import asyncio
from typing import List, Optional
from app.models import Job, UserProfile
from app.schemas.calliope_profile import CalliopeProfile
from app.sources.linkedin import fetch_linkedin_jobs
from app.sources.rss_sources import fetch_rss_jobs
from app.filters import calculate_score
from app.config import DATA_FILE_PATH, KEYWORD_WEIGHTS
from pathlib import Path

class AtlasEngine:
    def __init__(self):
        self.profile: Optional[UserProfile] = None
        self.calliope_profile: Optional[CalliopeProfile] = None
        self.processed_jobs: List[Job] = []

    def update_profile(self, profile: UserProfile):
        self.profile = profile
        weights = {s.strip().lower(): 25 for s in profile.stacks.split(",") if s.strip()}
        weights.update({k.strip().lower(): 15 for k in profile.keywords.split(",") if k.strip()})
        self.profile.active_weights = weights

    def update_calliope_profile(self, profile: CalliopeProfile):
        """
        Atualiza o motor com um Calliope Profile (input contextual opcional).
        Este profile enriquece o contexto de matching baseado na identidade estruturada.
        """
        self.calliope_profile = profile
        # Estratégia de pesos baseada no Calliope Profile para enriquecimento do scoring.
        # This weighting strategy is an initial heuristic and may evolve over time.
        weights = {s.strip().lower(): 30 for s in profile.core_stacks}
        weights.update({k.strip().lower(): 20 for k in profile.experience_keywords})
        # O foco de role atua como um sinal adicional prioritário
        weights[profile.role_focus.lower()] = 40
        
        # Se existir um UserProfile (legacy), mesclamos ou priorizamos o Calliope
        if not self.profile:
            self.profile = UserProfile(stacks=",".join(profile.core_stacks), keywords=",".join(profile.experience_keywords), resume_text=profile.market_intent)
        
        self.profile.active_weights = weights

    async def run_pipeline(self):
        """
        Executa o pipeline de matching.
        O Calliope Profile atua como um enriquecimento contextual se estiver disponível.
        O pipeline mantém seu funcionamento base (fallback) utilizando o UserProfile ou configurações padrão.
        """
        print("Executando Atlas Query Engine...")
        
        # O Calliope Profile enriquece a busca principal se disponível.
        if self.calliope_profile:
            search_query = f"{self.calliope_profile.role_focus} {' '.join(self.calliope_profile.core_stacks)}"
        else:
            search_query = self.profile.stacks if self.profile else ""
        
        tasks = [
            fetch_linkedin_jobs(search_query),
            fetch_rss_jobs("https://remoteok.com/remote-jobs.rss", "RemoteOK"),
            fetch_rss_jobs("https://www.nerdin.com.br/rss", "Nerdin")
        ]
        
        results = await asyncio.gather(*tasks)
        all_raw_jobs = [j for sub in results for j in sub]
        
        weights = self.profile.active_weights if (self.profile and self.profile.active_weights) else KEYWORD_WEIGHTS
        final_jobs = []
        
        for job in all_raw_jobs:
            score, fit_level, keywords = calculate_score(job, weights)
            job.score = score
            job.fit_level = fit_level
            job.matched_keywords = keywords
            
            # Adiciona motivo do match baseado no Calliope Profile se disponível
            if self.calliope_profile and score > 0:
                relevant_stacks = [s for s in self.calliope_profile.core_stacks if s.lower() in [k.lower() for k in keywords]]
                if relevant_stacks:
                    job.match_reason = f"Aligned with {self.calliope_profile.role_focus} focus and {', '.join(relevant_stacks)} stacks."
                else:
                    job.match_reason = f"Matches your market intent: {self.calliope_profile.market_intent}"
            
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
