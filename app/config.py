from typing import Dict, List, Literal
from enum import Enum

# Definições de pontuação
KEYWORD_WEIGHTS: Dict[str, int] = {
    "product": 25,
    "full stack": 20,
    "react": 15,
    "fastapi": 25,
    "python": 15,
    ".net": 10,
    "remote": 10
}

class FitThresholds:
    HIGH = 70
    MEDIUM = 40

class FitLevel(str, Enum):
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"

# Configurações de busca estratégica
QUERY_CLUSTERS = {
    "product": ["product engineer", "product developer"],
    "fullstack": ["full stack developer", "fullstack engineer"],
    "backend": ["backend engineer", ".net api", "fastapi developer", "python developer"],
    "frontend": ["react developer", "frontend engineer"]
}

LOCATIONS = ["Remote", "Brazil", "Worldwide"]
MAX_PAGES = [0, 25, 50]
DATA_FILE_PATH = "data/jobs.json"
