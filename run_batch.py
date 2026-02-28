#!/usr/bin/env python3
"""
Batch Runner — Generate multiple LinkedIn posts from a topic list.

Usage:
    python run_batch.py                    # Uses default topics
    python run_batch.py topics.txt         # Uses topics from file (one per line)

Outputs are saved to outputs/ with timestamps.
"""

import os
import sys
import time
from dotenv import load_dotenv

load_dotenv()

from config.settings import PipelineInput
from crew import build_crew
from utils.formatter import format_output


# ─── Default Topic Queue (Content Calendar) ────────────────────────

DEFAULT_TOPICS = [
    "The Explainability Governance Gap: Why 89% of banks aren't ready for AI at scale",
    "Agentic AI in banking: autonomy without accountability is a liability",
    "The EU AI Act August 2026 deadline: what Tier-1 banks should be doing now",
    "Why the FCA's principles-based approach to AI may not be enough",
    "AI governance is not a compliance function — it's enterprise architecture",
]


def load_topics(filepath: str = None) -> list[str]:
    """Load topics from file or return defaults."""
    if filepath and os.path.exists(filepath):
        with open(filepath, "r") as f:
            topics = [line.strip() for line in f if line.strip() and not line.startswith("#")]
        print(f"  ✓ Loaded {len(topics)} topics from {filepath}")
        return topics
    return DEFAULT_TOPICS


def run_batch(topics: list[str]):
    """Run the pipeline for each topic."""
    total = len(topics)
    results = []

    print(f"\n{'━' * 60}")
    print(f"  📋 BATCH MODE — {total} posts to generate")
    print(f"{'━' * 60}\n")

    for i, topic in enumerate(topics, 1):
        print(f"\n{'═' * 60}")
        print(f"  [{i}/{total}] {topic[:60]}{'...' if len(topic) > 60 else ''}")
        print(f"{'═' * 60}")

        pipeline_input = PipelineInput(
            topic=topic,
            audience="CIOs, CTOs, Tier-1 Bank Leaders, Big 4 Leaders, Regulators, Recruiters",
            goal="authority",
            tone="strategic",
            geography="UK / EMEA",
        )

        try:
            crew = build_crew(pipeline_input, verbose=False)
            start = time.time()
            result = crew.kickoff()
            elapsed = time.time() - start

            filepath = format_output(pipeline_input, result)
            results.append({"topic": topic, "status": "✅", "file": filepath, "time": elapsed})
            print(f"  ✅ Saved: {filepath} ({int(elapsed)}s)")

        except Exception as e:
            results.append({"topic": topic, "status": "❌", "error": str(e), "time": 0})
            print(f"  ❌ Failed: {e}")

    # Summary
    print(f"\n{'━' * 60}")
    print(f"  BATCH COMPLETE — {sum(1 for r in results if r['status'] == '✅')}/{total} succeeded")
    print(f"{'━' * 60}")
    for r in results:
        if r["status"] == "✅":
            print(f"  {r['status']} {r['topic'][:50]}  →  {r['file']}")
        else:
            print(f"  {r['status']} {r['topic'][:50]}  →  {r.get('error', 'Unknown error')}")
    print()


if __name__ == "__main__":
    filepath = sys.argv[1] if len(sys.argv) > 1 else None
    topics = load_topics(filepath)
    run_batch(topics)
