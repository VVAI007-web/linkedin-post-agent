# LinkedIn Post Agent — CrewAI Multi-Agent Pipeline

A production-grade 5-agent pipeline that researches, writes, reviews, optimises, and schedules LinkedIn posts for senior decision-makers.

## Architecture

```
┌─────────────────────────────────────────────────┐
│               CrewAI Orchestrator                │
│                                                  │
│  ┌──────────┐   ┌──────────┐   ┌──────────┐    │
│  │ Research  │ → │  Writer  │ → │  Review  │    │
│  │  Agent    │   │  Agent   │   │  Agent   │    │
│  └──────────┘   └──────────┘   └──────────┘    │
│                                      │          │
│  ┌──────────┐   ┌──────────┐         │          │
│  │ Schedule  │ ← │ Optimise │ ←──────┘          │
│  │  Agent    │   │  Agent   │                   │
│  └──────────┘   └──────────┘                   │
│                                                  │
│  API: server.dev/api/keys                        │
│  Model: Claude Sonnet 4 (default)                │
│  Tools: SerperDev Search, Web Scraper            │
└─────────────────────────────────────────────────┘
```

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Configure environment
cp .env.example .env
# Edit .env with your API keys

# 3. Run the pipeline
python main.py --topic "Why AI governance is the real competitive moat in banking"

# 4. Run with all options
python main.py \
  --topic "Explainability gaps in banking AI" \
  --audience "CIOs, CTOs, Tier-1 Bank Leaders" \
  --tone "strategic" \
  --goal "authority" \
  --geography "UK / EMEA"
```

## Configuration

Set your API keys in `.env`:

```env
OPENAI_API_BASE=https://server.dev/api/keys
OPENAI_API_KEY=your-key-here
SERPER_API_KEY=your-serper-key    # Optional: for live web research
```

## Output

The pipeline produces a structured markdown file in `outputs/` containing:
- Research brief with data-backed insights
- Draft V1
- Review scores and critique
- Refined V2 (optimised, ready to post)
- Posting schedule recommendation
