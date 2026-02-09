from fastapi import FastAPI, Request, BackgroundTasks, Query
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from typing import List, Optional

from app.engine import AtlasEngine
from app.models import Job, UserProfile

app = FastAPI(title="Atlas Match Engine", version="1.1.0")

# Garante que as pastas existam
import os
os.makedirs("app/static", exist_ok=True)
os.makedirs("app/ui/templates", exist_ok=True)

app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/ui/templates")
engine = AtlasEngine()

@app.get("/atlas/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request):
    return templates.TemplateResponse("atlas_dashboard.html", {"request": request})

@app.post("/atlas/profile")
async def set_profile(profile: UserProfile):
    engine.update_profile(profile)
    return {"status": "success", "message": "Perfil atualizado"}

@app.post("/atlas/refresh")
async def refresh(background_tasks: BackgroundTasks):
    # Executamos em background para não travar a requisição HTTP
    background_tasks.add_task(engine.run_pipeline)
    return {"status": "success", "message": "Busca iniciada em background"}

@app.get("/atlas/matches", response_model=List[Job])
async def get_matches():
    # Retorna o que estiver na memória ou no arquivo
    return engine.processed_jobs if engine.processed_jobs else engine.load_jobs()

@app.get("/")
def root():
    return {"service": "Atlas Match Engine", "dashboard": "/atlas/dashboard"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=True)
