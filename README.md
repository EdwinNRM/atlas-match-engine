# Atlas Match Engine

Atlas Match Engine is a lightweight career intelligence service built to extend the ResumeOS ecosystem.

Instead of being just another job scraper, Atlas acts as a **profile-aware matching engine**. It aggregates opportunities from public sources such as LinkedIn Guest Jobs and RSS feeds, evaluates compatibility with a developer’s profile, and presents results through a minimal control panel.

## ✨ Core Ideas

* Profile-driven job discovery
* Multi-source aggregation (LinkedIn Guest, RSS, public APIs)
* Explainable matching logic
* Minimal product-oriented UI
* Modular architecture ready for microservice integration

## 🧠 How It Works

1. The user defines their professional profile (stacks, keywords, resume text).
2. Atlas expands queries intelligently and fetches jobs from public endpoints.
3. Each opportunity is scored internally and translated into human-readable compatibility levels.
4. The dashboard shows:
   * Compatibility level
   * Source of the job
   * Why the match happened

### Calliope Profile

The Atlas can be enriched by the Calliope Profile, an optional contextual input that is part of the Calliope ecosystem. When present, Atlas utilizes these additional signals (focus, stacks, and intent) to refine matching, while remaining an independent and functional service even without this profile.

## 🚀 Getting Started

### Prerequisites
* Python 3.11 or higher

### Installation
1. Clone the repository:
   ```bash
   git clone git@github.com:EdwinNRM/atlas-match-engine.git
   cd atlas-match-engine
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Running the Application
To start the engine and the control panel:
```bash
python run.py
```
Access the dashboard at: **http://127.0.0.1:8001/atlas/dashboard**

### Testing the Engine (CLI)
If you want to run a quick test of the ingestion and matching logic without the web interface:
```bash
python run_cli.py
```

## 🧩 Architecture

Atlas is designed as an independent service:

ResumeOS → Atlas Match Engine → Job Sources

This separation allows Atlas to evolve into a broader career intelligence layer without coupling it to the editor itself.

## 🚫 What Atlas Does NOT Do

* No authenticated scraping
* No automation of job applications
* No invasive data collection

Atlas only uses public endpoints and feeds.

## 🚀 Future Vision

Atlas is being developed as a modular system capable of:
* Profile-based opportunity discovery
* Market insights
* Skill gap analysis
* ResumeOS native integration

---
