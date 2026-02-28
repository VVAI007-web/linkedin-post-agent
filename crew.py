"""
LinkedIn Post Crew — Orchestrates the 5-agent pipeline.

This module wires together agents, tasks, and tools into a CrewAI Crew
that executes the Research → Write → Review → Optimise → Schedule pipeline.
"""

import os
from crewai import Crew, Task, Process
from typing import Optional

from config.settings import (
    PipelineInput,
    RESEARCH_TASK,
    WRITER_TASK,
    REVIEWER_TASK,
    OPTIMISER_TASK,
    SCHEDULER_TASK,
)
from agents.linkedin_agents import (
    create_research_agent,
    create_writer_agent,
    create_reviewer_agent,
    create_optimiser_agent,
    create_scheduler_agent,
)


def _try_load_search_tools():
    """Attempt to load web search tools. Returns (search_tool, scrape_tool) or (None, None)."""
    search_tool = None
    scrape_tool = None

    if os.getenv("SERPER_API_KEY"):
        try:
            from crewai_tools import SerperDevTool, ScrapeWebsiteTool
            search_tool = SerperDevTool(n_results=5)
            scrape_tool = ScrapeWebsiteTool()
            print("  ✓ Web search tools loaded (SerperDev)")
        except ImportError:
            print("  ⚠ crewai-tools not installed — research agent will use LLM knowledge only")
    else:
        print("  ⚠ SERPER_API_KEY not set — research agent will use LLM knowledge only")

    return search_tool, scrape_tool


def build_crew(pipeline_input: PipelineInput, verbose: bool = True) -> Crew:
    """
    Build and return the LinkedIn Post Crew.

    Args:
        pipeline_input: User-provided topic, audience, tone, etc.
        verbose: Whether to print agent reasoning steps.

    Returns:
        A configured Crew ready to execute via crew.kickoff().
    """
    context = pipeline_input.to_context_string()

    # ─── Load Tools ───────────────────────────────────────────
    print("\n⚡ Initialising LinkedIn Post Agent Pipeline...")
    search_tool, scrape_tool = _try_load_search_tools()

    # ─── Create Agents ────────────────────────────────────────
    print("  ✓ Creating agents...")
    research_agent = create_research_agent(search_tool, scrape_tool, verbose)
    writer_agent = create_writer_agent(verbose)
    reviewer_agent = create_reviewer_agent(verbose)
    optimiser_agent = create_optimiser_agent(verbose)
    scheduler_agent = create_scheduler_agent(verbose)

    # ─── Define Tasks (Sequential Pipeline) ───────────────────
    # Each task passes its output to the next via context injection.

    task_research = Task(
        description=RESEARCH_TASK.format(context=context),
        expected_output=(
            "A structured research brief with 3-5 insight angles, "
            "at least 1 data-backed statistic, regulatory context, "
            "a contrarian perspective, and executive 'why now'."
        ),
        agent=research_agent,
        output_key="research_output",
    )

    task_write = Task(
        description=WRITER_TASK.format(
            context=context,
            research_output="{research_output}",
        ),
        expected_output=(
            "A 150-250 word LinkedIn post with hook, context, insight, "
            "strategic implication, and call to action. Executive tone, "
            "no emojis, no hashtags."
        ),
        agent=writer_agent,
        context=[task_research],
        output_key="writer_output",
    )

    task_review = Task(
        description=REVIEWER_TASK.format(
            context=context,
            writer_output="{writer_output}",
        ),
        expected_output=(
            "Scores (1-10) for clarity, authority, differentiation, "
            "executive appeal, hook strength, CTA strength. "
            "Identified weaknesses. A refined version scoring 9+."
        ),
        agent=reviewer_agent,
        context=[task_research, task_write],
        output_key="reviewer_output",
    )

    task_optimise = Task(
        description=OPTIMISER_TASK.format(
            context=context,
            reviewer_output="{reviewer_output}",
        ),
        expected_output=(
            "Optimised post with improved first lines, 5-8 hashtags, "
            "engagement prediction, and formatting recommendations. "
            "Ready-to-publish format."
        ),
        agent=optimiser_agent,
        context=[task_research, task_write, task_review],
        output_key="optimiser_output",
    )

    task_schedule = Task(
        description=SCHEDULER_TASK.format(
            context=context,
            optimiser_output="{optimiser_output}",
        ),
        expected_output=(
            "Primary and backup posting windows (day/time/timezone), "
            "engagement plan for first 60 minutes, content calendar "
            "placement, and the final ready-to-publish post with hashtags."
        ),
        agent=scheduler_agent,
        context=[task_research, task_write, task_review, task_optimise],
        output_key="scheduler_output",
    )

    # ─── Assemble Crew ────────────────────────────────────────
    print("  ✓ Assembling crew...\n")

    crew = Crew(
        agents=[
            research_agent,
            writer_agent,
            reviewer_agent,
            optimiser_agent,
            scheduler_agent,
        ],
        tasks=[
            task_research,
            task_write,
            task_review,
            task_optimise,
            task_schedule,
        ],
        process=Process.sequential,
        verbose=verbose,
        memory=True,
        full_output=True,
        output_log_file="pipeline.log",
    )

    return crew
