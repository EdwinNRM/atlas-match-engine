import asyncio
from app.engine import AtlasEngine

async def main():
    engine = AtlasEngine()
    await engine.run_pipeline()
    
    jobs = engine.load_jobs()
    print(f"\n--- Resumo ---")
    print(f"Total de vagas salvas: {len(jobs)}")
    
    high_fit = [j for j in jobs if j.fit_level == 'HIGH']
    print(f"Vagas HIGH fit: {len(high_fit)}")
    
    if high_fit:
        print("\nTop 3 Vagas:")
        for job in high_fit[:3]:
            print(f"- [{job.score}] {job.title} @ {job.company}")
            print(f"  Reasons: {job.match_reason}")

if __name__ == "__main__":
    asyncio.run(main())
