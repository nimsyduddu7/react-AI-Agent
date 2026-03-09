"""
ReAct AI Agent — FastAPI Application
Exposes the ReAct agent via REST API.
"""

import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.agents.react_agent import run_agent
from app.models.schemas import AgentRequest, AgentResponse, AgentStep, HealthResponse
from app.tools.registry import get_all_tools

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)

VERSION = "1.0.0"


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"🚀 ReAct Agent API v{VERSION} starting up")
    logger.info(f"Tools loaded: {[t.name for t in get_all_tools()]}")
    yield
    logger.info("ReAct Agent API shutting down")


app = FastAPI(
    title="ReAct AI Agent API",
    description=(
        "A production-grade AI agent built on the ReAct (Reasoning + Acting) framework. "
        "Supports web search, document summarization, report generation, and math."
    ),
    version=VERSION,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", response_model=HealthResponse, tags=["System"])
async def health_check():
    """Check API health and list available tools."""
    tools = get_all_tools()
    return HealthResponse(
        status="healthy",
        version=VERSION,
        tools_available=[t.name for t in tools],
    )


@app.post("/run", response_model=AgentResponse, tags=["Agent"])
async def run(request: AgentRequest):
    """
    Run the ReAct agent on a query.

    The agent will reason step-by-step, using tools as needed,
    before returning a final answer.
    """
    logger.info(f"Agent query received: '{request.query[:80]}...'")

    if not os.getenv("ANTHROPIC_API_KEY"):
        raise HTTPException(
            status_code=503,
            detail="ANTHROPIC_API_KEY not configured. Set it in your .env file.",
        )

    result = run_agent(
        query=request.query,
        model=request.model,
        max_iterations=request.max_iterations,
        temperature=request.temperature,
        verbose=False,
    )

    steps = [AgentStep(**s) for s in result.get("steps", [])]

    return AgentResponse(
        success=result["success"],
        query=result["query"],
        answer=result.get("answer"),
        steps=steps,
        step_count=result["step_count"],
        error=result.get("error"),
    )


@app.get("/tools", tags=["System"])
async def list_tools():
    """List all available agent tools with descriptions."""
    tools = get_all_tools()
    return {
        "tools": [
            {"name": t.name, "description": t.description}
            for t in tools
        ]
    }
