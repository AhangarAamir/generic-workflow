import logging
from typing import Dict, Any, Optional
from uuid import UUID
from src.execution.checkpoint_store import CheckpointStore
from src.graph_builder.state_schema import WorkflowState

logger = logging.getLogger(__name__)

class StateManager:
    """
    Manages the state of workflow executions, including saving and loading checkpoints.
    """
    def __init__(self, checkpoint_store: CheckpointStore):
        self.checkpoint_store = checkpoint_store

    async def save_checkpoint(self, execution_id: UUID, node_id: str, state: WorkflowState):
        """Save checkpoint to database."""
        logger.debug(f"Saving checkpoint for execution '{execution_id}' at node '{node_id}'.")
        self.checkpoint_store.save_checkpoint(execution_id, node_id, dict(state)) # Convert WorkflowState to dict

    async def load_checkpoint(self, execution_id: UUID) -> Optional[WorkflowState]:
        """Load last checkpoint for resuming."""
        logger.debug(f"Loading checkpoint for execution '{execution_id}'.")
        state_data = self.checkpoint_store.load_checkpoint(execution_id)
        if state_data:
            return WorkflowState(**state_data) # Convert dict back to WorkflowState
        return None

    async def get_state(self, execution_id: UUID) -> Optional[WorkflowState]:
        """
        Get current state of execution.
        For now, this is equivalent to loading the latest checkpoint.
        """
        return await self.load_checkpoint(execution_id)
