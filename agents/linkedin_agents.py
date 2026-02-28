"""
Agent definitions for the LinkedIn Post pipeline.

Each agent has a specific role, goal, and backstory that shapes its behaviour.
Tools are assigned based on what each agent needs to accomplish its task.
"""

from crewai import Agent
from typing import Optional

from config.settings import (
    RESEARCH_BACKSTORY,
    WRITER_BACKSTORY,
    REVIEWER_BACKSTORY,
    OPTIMISER_BACKSTORY,
    SCHEDULER_BACKSTORY,
)


def create_research_agent(
    search_tool=None,
    scrape_tool=None,
    verbose: bool = True,
) -> Agent:
    """
    Agent 1: Research Agent
    Conducts deep research on the topic, finds trends, data, and contrarian angles.
    """
    tools = []
    if search_tool:
        tools.append(search_tool)
    if scrape_tool:
        tools.append(scrape_tool)

    return Agent(
        role="Senior Research Analyst — AI Governance & Financial Services",
        goal=(
            "Produce a data-backed, insight-rich research brief on the given topic. "
            "Focus on non-obvious angles, credible statistics, regulatory context, "
            "and a contrarian perspective that will differentiate the LinkedIn post "
            "from generic AI commentary."
        ),
        backstory=RESEARCH_BACKSTORY,
        tools=tools,
        verbose=verbose,
        allow_delegation=False,
        max_iter=5,
        memory=True,
    )


def create_writer_agent(verbose: bool = True) -> Agent:
    """
    Agent 2: Writer Agent
    Crafts a compelling LinkedIn post from the research brief.
    """
    return Agent(
        role="Executive LinkedIn Ghostwriter",
        goal=(
            "Write a scroll-stopping LinkedIn post that positions the author as a "
            "senior authority on the topic. The post must be sharp, substantive, "
            "and free of marketing language. It should read like something a CIO "
            "would share in a leadership Slack channel."
        ),
        backstory=WRITER_BACKSTORY,
        tools=[],
        verbose=verbose,
        allow_delegation=False,
        memory=True,
    )


def create_reviewer_agent(verbose: bool = True) -> Agent:
    """
    Agent 3: Review Agent
    Scores and critiques the draft, then produces a refined version.
    """
    return Agent(
        role="Senior Editorial Strategist — Executive Communications",
        goal=(
            "Score the LinkedIn post across 6 dimensions (clarity, authority, "
            "differentiation, executive appeal, hook strength, CTA strength). "
            "Identify specific weaknesses and produce a refined version that "
            "scores 9+ across all dimensions."
        ),
        backstory=REVIEWER_BACKSTORY,
        tools=[],
        verbose=verbose,
        allow_delegation=False,
        memory=True,
    )


def create_optimiser_agent(verbose: bool = True) -> Agent:
    """
    Agent 4: Optimise Agent
    Optimises for LinkedIn algorithm, mobile readability, and hashtags.
    """
    return Agent(
        role="LinkedIn Growth & Optimisation Strategist",
        goal=(
            "Optimise the reviewed post for maximum reach among senior "
            "decision-makers. Improve mobile scroll performance, add strategic "
            "hashtags, predict engagement type, and produce a ready-to-publish "
            "final version."
        ),
        backstory=OPTIMISER_BACKSTORY,
        tools=[],
        verbose=verbose,
        allow_delegation=False,
        memory=True,
    )


def create_scheduler_agent(verbose: bool = True) -> Agent:
    """
    Agent 5: Schedule Agent
    Recommends optimal posting window and engagement strategy.
    """
    return Agent(
        role="Publishing Strategy Analyst — UK/EMEA Financial Services",
        goal=(
            "Recommend the optimal posting window for UK/EMEA senior professionals "
            "in financial services and AI. Provide a detailed engagement plan for "
            "the first 60 minutes, content calendar placement, and the final "
            "ready-to-publish post."
        ),
        backstory=SCHEDULER_BACKSTORY,
        tools=[],
        verbose=verbose,
        allow_delegation=False,
        memory=True,
    )
