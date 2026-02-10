from typing import List, Tuple, Dict, Optional
from app.models import Job, FitLevel
from app.config import KEYWORD_WEIGHTS, FitThresholds

def calculate_score(job: Job, custom_weights: Optional[Dict[str, int]] = None) -> Tuple[int, FitLevel, List[str]]:
    score = 0
    found_keywords = []
    
    weights_to_use = custom_weights if custom_weights else KEYWORD_WEIGHTS
    text_corpus = f"{job.title} {job.description} {job.source}".lower()
    
    for keyword, weight in weights_to_use.items():
        if keyword in text_corpus:
            score += weight
            found_keywords.append(keyword)
            
    score = min(score, 100)
    
    if score >= FitThresholds.HIGH:
        fit_level = FitLevel.HIGH
    elif score >= FitThresholds.MEDIUM:
        fit_level = FitLevel.MEDIUM
    else:
        fit_level = FitLevel.LOW
        
    return score, fit_level, found_keywords
