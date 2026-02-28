#!/usr/bin/env python3
"""
LinkedIn Post Agent — Main Entry Point

Usage:
    python main.py --topic "Your topic here"
    python main.py --topic "AI governance" --audience "CIOs" --tone "provocative"
    python main.py --interactive
"""

import os
import sys
import argparse
import time
from datetime import datetime
from dotenv import load_dotenv

# Load environment before any other imports
load_dotenv()

# ─── Validate API Configuration ──────────────────────────────────────

def validate_env():
    """Ensure required environment variables are set."""
    api_base = os.getenv("OPENAI_API_BASE")
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key or api_key == "your-api-key-here":
        print("\n❌ ERROR: OPENAI_API_KEY not configured.")
        print("   1. Copy .env.example to .env")
        print("   2. Set your API key from server.dev/api/keys")
        print("   3. Run again\n")
        sys.exit(1)

    if not api_base:
        os.environ["OPENAI_API_BASE"] = "https://server.dev/api/keys"
        print("  ℹ  Using default API base: https://server.dev/api/keys")

    model = os.getenv("OPENAI_MODEL_NAME", "claude-sonnet-4-20250514")
    print(f"  ✓ API: {os.getenv('OPENAI_API_BASE')}")
    print(f"  ✓ Model: {model}")

    return True


# ─── CLI Argument Parser ──────────────────────────────────────────────

def parse_args():
    parser = argparse.ArgumentParser(
        description="LinkedIn Post Agent — 5-Agent CrewAI Pipeline",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --topic "Why AI governance is the real moat in banking"
  python main.py --topic "Explainability gaps" --tone provocative --goal interview
  python main.py --interactive
        """,
    )
    parser.add_argument(
        "--topic", "-t",
        type=str,
        help="The topic for the LinkedIn post",
    )
    parser.add_argument(
        "--audience", "-a",
        type=str,
        default="CIOs, CTOs, Tier-1 Bank Leaders, Big 4 Consultancy Leaders, Regulators, Recruiters",
        help="Target audience (default: senior BFSI decision-makers)",
    )
    parser.add_argument(
        "--goal", "-g",
        type=str,
        choices=["authority", "interview", "lead_gen", "influence"],
        default="authority",
        help="Primary goal (default: authority)",
    )
    parser.add_argument(
        "--tone",
        type=str,
        choices=["strategic", "provocative", "storytelling", "data-driven", "casual"],
        default="strategic",
        help="Tone preference (default: strategic)",
    )
    parser.add_argument(
        "--geography",
        type=str,
        default="UK / EMEA",
        help="Geographic focus (default: UK / EMEA)",
    )
    parser.add_argument(
        "--domain",
        type=str,
        default="BFSI, AI Governance, Enterprise AI Architecture",
        help="Domain context",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default=os.getenv("OUTPUT_DIR", "outputs"),
        help="Output directory (default: outputs/)",
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        default=os.getenv("VERBOSE", "true").lower() == "true",
        help="Show agent reasoning (default: true)",
    )
    parser.add_argument(
        "--quiet", "-q",
        action="store_true",
        help="Minimal output — suppress agent reasoning",
    )
    parser.add_argument(
        "--interactive", "-i",
        action="store_true",
        help="Run in interactive mode (prompts for inputs)",
    )

    return parser.parse_args()


# ─── Interactive Mode ─────────────────────────────────────────────────

def interactive_input():
    """Prompt user for inputs interactively."""
    print("\n" + "=" * 60)
    print("  LINKEDIN POST AGENT — Interactive Mode")
    print("=" * 60 + "\n")

    topic = input("📝 Topic (required): ").strip()
    if not topic:
        print("❌ Topic is required.")
        sys.exit(1)

    print("\n  Target Audience (press Enter for default):")
    print("  Default: CIOs, CTOs, Tier-1 Bank Leaders, Big 4 Leaders, Regulators, Recruiters")
    audience = input("  → ").strip()
    if not audience:
        audience = "CIOs, CTOs, Tier-1 Bank Leaders, Big 4 Consultancy Leaders, Regulators, Recruiters"

    print("\n  Goal: [1] Authority  [2] Interview positioning  [3] Lead gen  [4] Strategic influence")
    goal_map = {"1": "authority", "2": "interview", "3": "lead_gen", "4": "influence"}
    goal_choice = input("  → (1-4, default 1): ").strip()
    goal = goal_map.get(goal_choice, "authority")

    print("\n  Tone: [1] Strategic  [2] Provocative  [3] Storytelling  [4] Data-driven  [5] Casual")
    tone_map = {"1": "strategic", "2": "provocative", "3": "storytelling", "4": "data-driven", "5": "casual"}
    tone_choice = input("  → (1-5, default 1): ").strip()
    tone = tone_map.get(tone_choice, "strategic")

    geography = input("\n  Geography (default: UK / EMEA): ").strip() or "UK / EMEA"

    return topic, audience, goal, tone, geography


# ─── Main ─────────────────────────────────────────────────────────────

def main():
    print("\n" + "━" * 60)
    print("  ⚡ LINKEDIN POST AGENT — CrewAI Pipeline")
    print("  5 Agents: Research → Write → Review → Optimise → Schedule")
    print("━" * 60 + "\n")

    args = parse_args()

    # Validate environment
    validate_env()

    # Get inputs
    if args.interactive:
        topic, audience, goal, tone, geography = interactive_input()
    else:
        if not args.topic:
            print("\n❌ ERROR: --topic is required (or use --interactive mode)")
            print("   Example: python main.py --topic 'AI governance in banking'\n")
            sys.exit(1)
        topic = args.topic
        audience = args.audience
        goal = args.goal
        tone = args.tone
        geography = args.geography

    verbose = not args.quiet if args.quiet else args.verbose

    # Build pipeline input
    from config.settings import PipelineInput

    pipeline_input = PipelineInput(
        topic=topic,
        audience=audience,
        goal=goal,
        tone=tone,
        geography=geography,
        domain_context=args.domain if hasattr(args, "domain") else "BFSI, AI Governance",
    )

    print(f"\n{'─' * 60}")
    print(f"  Topic:    {pipeline_input.topic}")
    print(f"  Audience: {pipeline_input.audience}")
    print(f"  Goal:     {pipeline_input.goal}")
    print(f"  Tone:     {pipeline_input.tone}")
    print(f"  Geo:      {pipeline_input.geography}")
    print(f"{'─' * 60}\n")

    # Build and run crew
    from crew import build_crew
    from utils.formatter import format_output, extract_final_post

    crew = build_crew(pipeline_input, verbose=verbose)

    print("🚀 Running pipeline...\n")
    start = time.time()

    result = crew.kickoff()

    elapsed = time.time() - start
    minutes = int(elapsed // 60)
    seconds = int(elapsed % 60)

    # Format and save output
    output_dir = args.output_dir if hasattr(args, "output_dir") else "outputs"
    filepath = format_output(pipeline_input, result, output_dir)

    # Summary
    print(f"\n{'━' * 60}")
    print(f"  ✅ PIPELINE COMPLETE")
    print(f"  ⏱  Time: {minutes}m {seconds}s")
    print(f"  📄 Full output: {filepath}")
    print(f"{'━' * 60}\n")

    # Print final post preview
    final_post = extract_final_post(result)
    print("📋 FINAL POST PREVIEW:")
    print("─" * 40)
    preview_lines = final_post.split("\n")[:15]
    print("\n".join(preview_lines))
    if len(final_post.split("\n")) > 15:
        print(f"  ... ({len(final_post.split(chr(10)))} lines total — see full output)")
    print("─" * 40)
    print(f"\n💡 Full output saved to: {filepath}\n")


if __name__ == "__main__":
    main()
