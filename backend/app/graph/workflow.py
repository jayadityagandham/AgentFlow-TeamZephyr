"""
WorkflowEngine - Orchestrates the sequential execution of agents.
Manages workflow lifecycle: create -> run -> approve/reject.
Emits events via asyncio.Queue for SSE streaming.
"""
import asyncio
import logging
from datetime import datetime

from app.agents.planner import PlannerAgent
from app.agents.trigger_monitor import TriggerMonitorAgent
from app.agents.icp_matcher import ICPMatcherAgent
from app.agents.enrichment import EnrichmentAgent
from app.agents.contact_discovery import ContactDiscoveryAgent
from app.agents.summarizer import SummarizerAgent
from app.agents.outreach import OutreachAgent

logger = logging.getLogger(__name__)


class WorkflowEngine:
    """Orchestrates the sequential execution of agents based on a plan."""

    def __init__(self):
        self.workflows = {}  # workflow_id -> workflow state

    async def create_workflow(
        self,
        workflow_id: str,
        config: dict,
        memory,
        event_bus: asyncio.Queue
    ):
        """Initialize and store workflow state."""
        self.workflows[workflow_id] = {
            "id": workflow_id,
            "status": "created",
            "config": config,
            "memory": memory,
            "event_bus": event_bus,
            "created_at": datetime.now().isoformat(),
            "agent_logs": []
        }
        logger.info(f"Workflow {workflow_id} created")

    async def run_workflow(self, workflow_id: str):
        """Execute the full agent pipeline sequentially."""
        wf = self.workflows.get(workflow_id)
        if not wf:
            raise ValueError(f"Workflow {workflow_id} not found")

        memory = wf["memory"]
        event_bus = wf["event_bus"]
        config = wf["config"]

        wf["status"] = "running"
        await memory.set("status", "running")
        await event_bus.put({
            "agent": "System",
            "status": "started",
            "message": "Workflow execution started",
            "timestamp": datetime.now().isoformat()
        })

        # Instantiate all agents
        planner = PlannerAgent()
        trigger_monitor = TriggerMonitorAgent()
        icp_matcher = ICPMatcherAgent()
        enrichment = EnrichmentAgent()
        contact_discovery = ContactDiscoveryAgent()
        summarizer = SummarizerAgent()

        # Agent pipeline - sequential execution
        agents_pipeline = [
            ("PlannerAgent", planner),
            ("TriggerMonitor", trigger_monitor),
            ("ICPMatcher", icp_matcher),
            ("CompanyEnrichment", enrichment),
            ("ContactDiscovery", contact_discovery),
            ("Summarizer", summarizer),
        ]

        for agent_name, agent in agents_pipeline:
            try:
                logger.info(f"Starting agent: {agent_name}")
                await agent.emit(
                    event_bus, "running",
                    f"{agent_name} started..."
                )
                result = await agent.execute(config, memory, event_bus)
                log_entry = await agent.emit(
                    event_bus, "completed",
                    f"{agent_name} completed", result
                )
                wf["agent_logs"].append(log_entry)
            except Exception as e:
                logger.error(
                    f"Agent {agent_name} failed: {e}", exc_info=True
                )
                log_entry = await agent.emit(
                    event_bus, "error",
                    f"{agent_name} failed: {str(e)}"
                )
                wf["agent_logs"].append(log_entry)
                # Continue with remaining agents even on failure
            finally:
                # Always persist updated logs and status
                await memory.set("agent_logs", wf["agent_logs"])

        # Set status to awaiting_approval
        wf["status"] = "awaiting_approval"
        await memory.set("status", "awaiting_approval")
        await event_bus.put({
            "agent": "System",
            "status": "awaiting_approval",
            "message": "Workflow complete. Awaiting human approval.",
            "timestamp": datetime.now().isoformat()
        })

        logger.info(
            f"Workflow {workflow_id} completed, awaiting approval"
        )

    async def approve_workflow(self, workflow_id: str):
        """Approve a completed workflow."""
        wf = self.workflows.get(workflow_id)
        if not wf:
            raise ValueError(f"Workflow {workflow_id} not found")

        wf["status"] = "running"
        memory = wf["memory"]
        await memory.set("status", "running")
        await memory.set("human_approval", "approved")
        await wf["event_bus"].put({
            "agent": "System",
            "status": "approved",
            "message": "Workflow approved. Initiating outreach campaign...",
            "timestamp": datetime.now().isoformat()
        })
        logger.info(f"Workflow {workflow_id} approved")
        
        # We start the outreach in a separate task so it doesn't block the API
        asyncio.create_task(self.run_outreach(workflow_id))

    async def run_outreach(self, workflow_id: str):
        """Execute the Outreach Agent."""
        wf = self.workflows.get(workflow_id)
        if not wf:
            return

        memory = wf["memory"]
        event_bus = wf["event_bus"]
        config = wf["config"]

        outreach_agent = OutreachAgent()
        
        try:
            logger.info("Starting OutreachAgent")
            await outreach_agent.emit(
                event_bus, "running",
                "OutreachAgent started..."
            )
            result = await outreach_agent.execute(config, memory, event_bus)
            log_entry = await outreach_agent.emit(
                event_bus, "completed",
                "OutreachAgent completed", result
            )
            wf["agent_logs"].append(log_entry)
        except Exception as e:
            logger.error(f"OutreachAgent failed: {e}", exc_info=True)
            log_entry = await outreach_agent.emit(
                event_bus, "error",
                f"OutreachAgent failed: {str(e)}"
            )
            wf["agent_logs"].append(log_entry)
        finally:
            await memory.set("agent_logs", wf["agent_logs"])

        wf["status"] = "completed"
        await memory.set("status", "completed")
        await event_bus.put({
            "agent": "System",
            "status": "completed",
            "message": "Outreach campaign generated successfully.",
            "timestamp": datetime.now().isoformat()
        })
        logger.info(f"Workflow {workflow_id} fully completed")

    async def reject_workflow(
        self, workflow_id: str, feedback: str = ""
    ):
        """Reject a completed workflow with optional feedback."""
        wf = self.workflows.get(workflow_id)
        if not wf:
            raise ValueError(f"Workflow {workflow_id} not found")

        wf["status"] = "running"
        memory = wf["memory"]
        await memory.set("status", "running")
        await memory.set("human_approval", "rejected")
        await memory.set("rejection_feedback", feedback)
        
        await wf["event_bus"].put({
            "agent": "System",
            "status": "running",
            "message": f"Workflow rejected. Feedback: {feedback}. Restarting PlannerAgent...",
            "timestamp": datetime.now().isoformat()
        })
        logger.info(f"Workflow {workflow_id} rejected. Feedback: {feedback}")
        
        # Restart the workflow from the beginning
        asyncio.create_task(self.run_workflow(workflow_id))

    def get_workflow(self, workflow_id: str) -> dict:
        """Get workflow state by ID."""
        return self.workflows.get(workflow_id)

    def list_workflows(self) -> list:
        """List all workflows."""
        return [
            {
                "id": wf["id"],
                "status": wf["status"],
                "created_at": wf["created_at"],
                "objective": wf["config"].get("objective", "")
            }
            for wf in self.workflows.values()
        ]
