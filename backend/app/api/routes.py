"""
API routes for AgentFlow AI platform.
"""
import uuid
import asyncio
import logging
from datetime import datetime
from typing import Dict
from fastapi import APIRouter, BackgroundTasks, HTTPException
from sse_starlette.sse import EventSourceResponse

from app.models import (
    WorkflowCreateRequest,
    WorkflowResponse,
    WorkflowDetail,
    ApprovalRequest
)
from app.graph.workflow import WorkflowEngine
from app.memory import SharedMemory
from app.config import DEFAULT_ICP_CONFIG, DEFAULT_PERSONA_CONFIG

import json

logger = logging.getLogger(__name__)
router = APIRouter()
engine = WorkflowEngine()

# Store active event buses (workflow_id -> asyncio.Queue)
event_buses: Dict[str, asyncio.Queue] = {}


@router.post("/workflows", response_model=WorkflowResponse)
async def create_workflow(
    request: WorkflowCreateRequest,
    background_tasks: BackgroundTasks
):
    """Create a new customer discovery workflow and start it in the background."""
    workflow_id = str(uuid.uuid4())
    
    # Merge default configs if not provided
    icp_config = request.icp_config.dict() if request.icp_config else DEFAULT_ICP_CONFIG
    persona_config = [p.dict() for p in request.persona_config] if request.persona_config else DEFAULT_PERSONA_CONFIG
    trigger_keywords = request.trigger_keywords or ["funding", "hiring", "expansion"]
    
    config = {
        "objective": request.objective,
        "icp_config": icp_config,
        "persona_config": persona_config,
        "trigger_keywords": trigger_keywords
    }
    
    # Initialize SharedMemory
    memory = SharedMemory(workflow_id)
    await memory.set("objective", request.objective)
    await memory.set("icp_config", icp_config)
    await memory.set("persona_config", persona_config)
    await memory.set("trigger_keywords", trigger_keywords)
    await memory.set("status", "created")
    await memory.set("created_at", datetime.now().isoformat())
    await memory.set("agent_logs", [])
    await memory.set("matched_companies", [])
    await memory.set("enriched_companies", [])
    await memory.set("contacts", [])
    await memory.set("summary", None)
    await memory.set("human_approval", "pending")
    
    # Create Event Queue
    queue = asyncio.Queue()
    event_buses[workflow_id] = queue
    
    # Register workflow with engine
    await engine.create_workflow(workflow_id, config, memory, queue)
    
    # Start execution in the background
    background_tasks.add_task(engine.run_workflow, workflow_id)
    
    return WorkflowResponse(
        workflow_id=workflow_id,
        status="created",
        created_at=datetime.now().isoformat(),
        objective=request.objective
    )


@router.get("/workflows")
async def list_workflows():
    """List all workflows."""
    return engine.list_workflows()


@router.get("/workflows/{workflow_id}", response_model=WorkflowDetail)
async def get_workflow(workflow_id: str):
    """Get the complete details of a specific workflow, loaded from SharedMemory."""
    # Check engine cache first, otherwise load from SharedMemory
    wf_state = engine.get_workflow(workflow_id)
    
    # If not in active engine memory, check if file exists
    memory = SharedMemory(workflow_id)
    stored_data = await memory.get_all()
    
    if not stored_data:
        raise HTTPException(status_code=404, detail="Workflow not found")
        
    status = wf_state["status"] if wf_state else stored_data.get("status", "completed")
    
    return WorkflowDetail(
        workflow_id=workflow_id,
        status=status,
        created_at=stored_data.get("created_at", datetime.now().isoformat()),
        objective=stored_data.get("objective", ""),
        agent_logs=stored_data.get("agent_logs", []),
        companies=stored_data.get("enriched_companies", []) or stored_data.get("matched_companies", []),
        contacts=stored_data.get("contacts", []),
        summary=stored_data.get("summary", None),
        human_approval=stored_data.get("human_approval", "pending"),
        generated_emails=stored_data.get("generated_emails", [])
    )


@router.get("/workflows/{workflow_id}/stream")
async def stream_workflow(workflow_id: str):
    """Stream real-time agent updates using Server-Sent Events (SSE)."""
    if workflow_id not in event_buses:
        # Create queue if not exists (for reconnects)
        event_buses[workflow_id] = asyncio.Queue()
        
    queue = event_buses[workflow_id]
    
    async def event_generator():
        try:
            while True:
                event = await queue.get()
                # Yield the event formatted as Server-Sent Event
                yield {"data": json.dumps(event)}
                queue.task_done()
        except asyncio.CancelledError:
            logger.info(f"SSE client disconnected for workflow {workflow_id}")
            
    return EventSourceResponse(event_generator())


@router.post("/workflows/{workflow_id}/approve")
async def approve_workflow(workflow_id: str):
    """Approve recommendations and move workflow to approved status."""
    try:
        await engine.approve_workflow(workflow_id)
        return {"status": "approved"}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/workflows/{workflow_id}/reject")
async def reject_workflow(workflow_id: str, request: ApprovalRequest):
    """Reject recommendations with feedback."""
    try:
        feedback = request.feedback or ""
        await engine.reject_workflow(workflow_id, feedback)
        # Update memory status
        memory = SharedMemory(workflow_id)
        await memory.set("status", "rejected")
        return {"status": "rejected"}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/config/defaults")
async def get_defaults():
    """Get the default ICP and Persona configuration."""
    return {
        "icp_config": DEFAULT_ICP_CONFIG,
        "persona_config": DEFAULT_PERSONA_CONFIG
    }
