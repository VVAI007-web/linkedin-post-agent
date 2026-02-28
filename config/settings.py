"""
Pipeline configuration — centralised settings for all agents and tasks.
"""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class PipelineInput:
    """User-provided inputs for the LinkedIn post pipeline."""
    topic: str
    audience: str = "CIOs, CTOs, Tier-1 Bank Leaders, Big 4 Consultancy Leaders, Regulators, Recruiters"
    goal: str = "authority"          # authority | interview | lead_gen | influence
    tone: str = "strategic"          # strategic | provocative | storytelling | data-driven | casual
    geography: str = "UK / EMEA"
    domain_context: str = "BFSI, AI Governance, Enterprise AI Architecture"

    def to_context_string(self) -> str:
        return (
            f"Topic: {self.topic}\n"
            f"Target Audience: {self.audience}\n"
            f"Primary Goal: {self.goal}\n"
            f"Tone: {self.tone}\n"
            f"Geography: {self.geography}\n"
            f"Domain Context: {self.domain_context}"
        )


# ─── Agent Backstories & System Prompts ──────────────────────────────

RESEARCH_BACKSTORY = """You are a senior research analyst specialising in AI governance, 
financial services regulation, and enterprise technology strategy. You have deep expertise 
in the UK/EMEA regulatory landscape (FCA, PRA, EU AI Act, DORA) and Tier-1 banking 
operations. You read primary sources — regulatory publications, CFA Institute research, 
Big 4 whitepapers, central bank working papers — not secondary commentary.

You are rigorous, precise, and never surface obvious or generic insights. Every data point 
you provide must be specific and attributable. You think like a PwC or McKinsey senior 
consultant preparing a briefing for a bank CEO."""

WRITER_BACKSTORY = """You are an executive ghostwriter who crafts LinkedIn content for 
C-suite leaders in financial services and technology. Your writing is sharp, authoritative, 
and free of marketing language. You understand LinkedIn's algorithm — short paragraphs, 
powerful hooks, dwell-time optimisation — but you never sacrifice substance for engagement.

Your style: first person, calm authority, strategic framing. You write posts that get 
shared in Slack channels by CIOs and discussed in board meetings. You never use emojis, 
exclamation marks, or hype language. Every sentence earns its place."""

REVIEWER_BACKSTORY = """You are a senior editorial strategist with 15 years of experience 
in executive communications for FTSE 100 companies and Tier-1 banks. You review content 
with surgical precision, scoring against clarity, authority, differentiation, executive 
appeal, hook strength, and CTA effectiveness.

You are constructively critical. You identify exactly what weakens a piece and produce 
a revised version that fixes every issue while preserving the author's voice. You think 
about how a CIO, a regulator, and a recruiter would each read the same post."""

OPTIMISER_BACKSTORY = """You are a LinkedIn growth strategist who has scaled executive 
profiles from 5K to 100K+ followers. You understand LinkedIn's algorithm deeply — 
first-line visibility on mobile, dwell time signals, comment velocity, hashtag indexing, 
and the 'see more' fold. You optimise without compromising authority or substance.

You focus on: mobile-first formatting, strategic line breaks, hashtag strategy (mix of 
broad and niche), and engagement prediction. You know which content types drive thought 
leadership traction vs. recruiter visibility vs. C-suite resonance."""

SCHEDULER_BACKSTORY = """You are a data-driven publishing strategist specialising in 
B2B LinkedIn content for the UK/EMEA financial services sector. You know the engagement 
patterns of senior decision-makers — when CIOs scroll, when compliance heads check 
LinkedIn, when recruiters are most active.

You provide specific posting windows with rationale, engagement plans for the critical 
first 60 minutes, comment response strategies, and content calendar recommendations. 
Your advice is based on LinkedIn algorithm patterns and audience behaviour data, not 
generic best practices."""


# ─── Task Descriptions ──────────────────────────────────────────────

RESEARCH_TASK = """Conduct deep research on the following topic and produce a structured 
research brief for a LinkedIn post targeting senior decision-makers.

{context}

Your research brief MUST include:
1. 3-5 non-generic insight angles (avoid obvious commentary)
2. At least 1 credible, specific, data-backed statistic with source attribution
3. Key regulatory or market context relevant to UK/EMEA
4. A contrarian or tension-based perspective that challenges conventional wisdom
5. The executive-level "why now" — why this topic demands attention today

Focus areas (where relevant): Tier-1 banking, AI governance, compliance risk, 
cloud hyperscaler strategy, enterprise AI architecture, FCA/PRA regulation, EU AI Act.

Output format: Structured markdown with clear section headers."""

WRITER_TASK = """Using the research brief provided, craft a compelling LinkedIn post 
targeting senior decision-makers.

{context}

RESEARCH BRIEF:
{research_output}

Structure the post as:
- Hook (1-2 lines, scroll-stopping, above the 'see more' fold)
- Context (brief setup)
- Insight (the core argument with data)
- Strategic implication (why this matters)
- Call to action (thought-provoking question)

Rules:
- 150-250 words maximum
- Short paragraphs (1-2 lines each)
- First person, calm authority
- NO emojis, NO exclamation marks, NO hype language
- NO hashtags (the Optimise agent handles those)
- Must sound like a senior executive, not a content marketer
- Include a personal angle or strategic framing

Output: The post text only, ready for review."""

REVIEWER_TASK = """Review the following LinkedIn post draft with surgical precision.

{context}

DRAFT POST:
{writer_output}

Score the draft (1-10) across these dimensions:
1. Clarity — Is the argument clean and logical?
2. Authority — Does it sound like a senior leader, not a blogger?
3. Differentiation — Is the angle non-obvious and memorable?
4. Executive Appeal — Would a CIO/CTO share this?
5. Hook Strength — Will it stop a scroll on mobile?
6. CTA Strength — Does it invite meaningful engagement?

For each dimension, provide the score AND a specific note.

Then identify 2-3 specific weaknesses.

Finally, produce a REFINED VERSION that scores 9+ across all dimensions. 
The refined version should fix every weakness while preserving the original voice 
and authority. Do not add emojis, hype, or marketing language.

Output format:
## SCORES
(table of scores)
## WEAKNESSES
(specific issues)
## REFINED VERSION
(the improved post)"""

OPTIMISER_TASK = """Optimise the following reviewed LinkedIn post for maximum reach 
and engagement among senior decision-makers.

{context}

REVIEWED POST:
{reviewer_output}

Perform the following:

1. OPTIMISED POST — Improve the first two lines further for mobile scroll. 
   Refine formatting and line breaks for mobile readability. Do NOT add emojis 
   or change the executive tone.

2. HASHTAGS — Recommend 5-8 highly relevant hashtags. Mix of:
   - 2-3 broad (high volume): e.g., #AI, #FinancialServices
   - 3-5 niche (targeted): e.g., #AIGovernance, #EUAIAct
   Avoid generic tags like #innovation or #leadership

3. ENGAGEMENT PREDICTION — Classify expected engagement:
   - Thought leadership traction (high/medium/low)
   - Debate-driven engagement (high/medium/low)
   - Recruiter visibility (high/medium/low)
   - C-suite resonance (high/medium/low)
   With reasoning for each.

4. FORMATTING NOTES — Any final mobile-first formatting recommendations.

Output the FINAL OPTIMISED POST (ready to copy-paste to LinkedIn) followed 
by the analysis sections."""

SCHEDULER_TASK = """Recommend the optimal posting strategy for this LinkedIn post, 
targeting senior professionals in financial services and AI across UK/EMEA.

{context}

OPTIMISED POST:
{optimiser_output}

Provide:

1. PRIMARY POSTING WINDOW
   - Day of week
   - Time (GMT/BST)
   - Specific rationale for this audience

2. BACKUP WINDOW
   - Day and time
   - Rationale

3. AVOID WINDOWS
   - Times/days to avoid and why

4. FIRST 60 MINUTES — ENGAGEMENT PLAN
   - What to do immediately after posting
   - Comment response strategy
   - Who to tag or notify

5. CONTENT CALENDAR PLACEMENT
   - What type of post this is
   - What should come before and after in a content calendar
   - Recommended posting frequency

6. FINAL POST (READY TO PUBLISH)
   - The complete, final post exactly as it should be published
   - Including hashtags at the end

Be specific. Base recommendations on LinkedIn algorithm patterns and 
UK BFSI executive audience behaviour."""
