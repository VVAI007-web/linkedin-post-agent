from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel, Field
from typing import Optional
import os
import uuid
from dotenv import load_dotenv

# Load environment before any other imports
load_dotenv()

from config.settings import PipelineInput
from crew import build_crew
from utils.formatter import format_output, extract_final_post

app = FastAPI(
    title="LinkedIn Post Agent API",
    description="API to generate LinkedIn posts using a CrewAI 5-agent pipeline.",
    version="1.0.0"
)

# In-memory storage for job statuses (In a real app, use Redis or a DB)
jobs = {}

class PostRequest(BaseModel):
    topic: str = Field(..., description="The topic for the LinkedIn post")
    audience: str = Field(
        default="CIOs, CTOs, Tier-1 Bank Leaders, Big 4 Consultancy Leaders, Regulators, Recruiters",
        description="Target audience"
    )
    goal: str = Field(
        default="authority",
        description="Primary goal (authority, interview, lead_gen, influence)"
    )
    tone: str = Field(
        default="strategic",
        description="Tone preference (strategic, provocative, storytelling, data-driven, casual)"
    )
    geography: str = Field(
        default="UK / EMEA",
        description="Geographic focus"
    )
    domain: str = Field(
        default="BFSI, AI Governance, Enterprise AI Architecture",
        description="Domain context"
    )

class JobResponse(BaseModel):
    job_id: str
    status: str

class JobStatusResponse(BaseModel):
    job_id: str
    status: str
    output_file: Optional[str] = None
    final_post: Optional[str] = None
    error: Optional[str] = None

def run_agent_pipeline(job_id: str, request: PostRequest):
    """Background task to run the CrewAI pipeline."""
    try:
        jobs[job_id]["status"] = "running"
        
        # Build pipeline input
        pipeline_input = PipelineInput(
            topic=request.topic,
            audience=request.audience,
            goal=request.goal,
            tone=request.tone,
            geography=request.geography,
            domain_context=request.domain
        )
        
        # Build and run crew
        crew = build_crew(pipeline_input, verbose=True)
        result = crew.kickoff()
        
        # Format and save output
        output_dir = os.getenv("OUTPUT_DIR", "outputs")
        filepath = format_output(pipeline_input, result, output_dir)
        final_post = extract_final_post(result)
        
        jobs[job_id]["status"] = "completed"
        jobs[job_id]["output_file"] = filepath
        jobs[job_id]["final_post"] = final_post
        
    except Exception as e:
        jobs[job_id]["status"] = "failed"
        jobs[job_id]["error"] = str(e)


@app.post("/generate-post", response_model=JobResponse)
async def generate_post(request: PostRequest, background_tasks: BackgroundTasks):
    """
    Trigger the LinkedIn Post Agent pipeline.
    This runs asynchronously and returns a job_id.
    """
    job_id = str(uuid.uuid4())
    jobs[job_id] = {
        "status": "pending",
        "output_file": None,
        "final_post": None,
        "error": None
    }
    
    background_tasks.add_task(run_agent_pipeline, job_id, request)
    return {"job_id": job_id, "status": "pending"}

@app.get("/jobs/{job_id}", response_model=JobStatusResponse)
async def get_job_status(job_id: str):
    """
    Check the status of a specific job.
    """
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    return jobs[job_id]

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}
