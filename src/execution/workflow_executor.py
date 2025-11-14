import logging
from typing import Dict, Any
from uuid import UUID, uuid4
from datetime import datetime # Import datetime
from src.graph_builder.graph_factory import GraphFactory
from src.execution.state_manager import StateManager # Import StateManager
from src.core.database import Workflow, WorkflowExecution, db
from src.graph_builder.state_schema import WorkflowState
from src.workflow_generation.workflow_repository import WorkflowRepository
from src.agents.agent_registry import AgentRegistry
from src.tools.tool_registry import ToolRegistry
from langgraph.graph import StateGraph, END # Import END for graph termination

logger = logging.getLogger(__name__)

class WorkflowExecutor:
    """
    Responsible for executing workflows dynamically based on their JSON configurations.
    It builds the LangGraph, initializes state, runs the graph, and manages checkpoints.
    """
    def __init__(self, graph_factory: GraphFactory, state_manager: StateManager,
                 agent_registry: AgentRegistry, tool_registry: ToolRegistry):
        self.graph_factory = graph_factory
        self.state_manager = state_manager
        self.agent_registry = agent_registry
        self.tool_registry = tool_registry

    async def execute(self, workflow_id: UUID, entity_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        1. Load workflow JSON from repository.
        2. Build LangGraph using graph_factory.
        3. Initialize state with entity_data.
        4. Execute graph with state.
        5. Handle checkpoints for long-running workflows.
        6. Catch errors and retry if needed.
        7. Update execution status in database.
        8. Return final state.
        """
        logger.info(f"Starting execution for workflow ID: {workflow_id}, entity data: {entity_data}")
        
        workflow = WorkflowRepository.get_workflow_by_id(workflow_id)
        if not workflow:
            logger.error(f"Workflow with ID '{workflow_id}' not found.")
            raise ValueError(f"Workflow with ID '{workflow_id}' not found.")

        # 2. Build LangGraph
        # The graph factory needs agent and tool registries to create nodes
        # Ensure workflow.json_definition is passed as a dictionary
        compiled_graph = self.graph_factory.build_graph(dict(workflow.json_definition), self.agent_registry, self.tool_registry)

        # 3. Initialize state
        execution_id = uuid4()
        initial_state: WorkflowState = {
            "workflow_id": str(workflow_id),
            "execution_id": str(execution_id),
            "entity_id": entity_data.get("lead_id", str(uuid4())), # Use lead_id or generate new
            "current_node": "start", # Initial node, will be updated by graph
            "status": "pending",
            "data": entity_data, # Initial data for the workflow
            "errors": [],
            "history": []
        }
        
        # Create a new execution record in the database
        with db.atomic():
            workflow_execution = WorkflowExecution.create(
                id=execution_id,
                workflow=workflow,
                entity_id=initial_state["entity_id"],
                status="running",
                state=initial_state,
                created_at=datetime.now()
            )
        logger.info(f"Workflow execution '{execution_id}' started for entity '{initial_state['entity_id']}'.")

        final_state_data = initial_state
        try:
            # 4. Execute graph with state
            # LangGraph's stream method yields state updates
            async for s in compiled_graph.astream(initial_state):
                final_state_data = s
                current_node_id = final_state_data.get("current_node", "unknown")
                current_status = final_state_data.get("status", "running")
                logger.debug(f"Execution '{execution_id}' - Node: {current_node_id}, Status: {current_status}")
                
                # 5. Handle checkpoints for long-running workflows
                # Save checkpoint after each step (or periodically)
                await self.state_manager.save_checkpoint(
                    execution_id=execution_id,
                    node_id=current_node_id,
                    state=final_state_data
                )
                
                # Update the execution record in DB with latest state and status
                with db.atomic():
                    WorkflowExecution.update(
                        state=final_state_data,
                        status=current_status
                    ).where(WorkflowExecution.id == execution_id).execute()

            # After the graph finishes (reaches END or an error)
            final_status = final_state_data.get("status", "completed")
            if final_status != "failed" and "errors" in final_state_data and final_state_data["errors"]:
                final_status = "completed_with_errors" # Custom status for partial success

            with db.atomic():
                WorkflowExecution.update(
                    status=final_status,
                    state=final_state_data,
                    completed_at=datetime.now()
                ).where(WorkflowExecution.id == execution_id).execute()
            
            logger.info(f"Workflow execution '{execution_id}' completed with status: {final_status}.")
            return dict(final_state_data) # Explicitly cast to Dict[str, Any]

        except Exception as e:
            logger.error(f"Critical error during workflow execution '{execution_id}': {e}", exc_info=True)
            final_state_data["status"] = "failed"
            final_state_data["errors"].append(f"Critical execution error: {str(e)}")
            with db.atomic():
                WorkflowExecution.update(
                    status="failed",
                    state=final_state_data,
                    completed_at=datetime.now()
                ).where(WorkflowExecution.id == execution_id).execute()
            raise # Re-raise to indicate failure to calling polling agent or API
