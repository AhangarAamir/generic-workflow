import logging
from typing import Dict, Any, Optional
from uuid import UUID, uuid4 # Import uuid4
from datetime import datetime # Import datetime
from src.core.database import WorkflowCheckpoint, db
from peewee import DoesNotExist

logger = logging.getLogger(__name__)

class CheckpointStore:
    """
    Manages the persistence and retrieval of workflow execution checkpoints using Peewee.
    """
    @staticmethod
    def save_checkpoint(execution_id: UUID, node_id: str, state: Dict[str, Any]):
        """
        Saves a checkpoint for a given workflow execution.
        If a checkpoint for the execution_id and node_id already exists, it updates it.
        Otherwise, it creates a new one.
        """
        with db.atomic():
            try:
                # Try to find an existing checkpoint for this execution and node
                checkpoint = WorkflowCheckpoint.get(
                    (WorkflowCheckpoint.execution == execution_id) &
                    (WorkflowCheckpoint.node_id == node_id)
                )
                checkpoint.state = state
                checkpoint.timestamp = datetime.now() # Assuming datetime is imported
                checkpoint.save()
                logger.debug(f"Updated checkpoint for execution '{execution_id}' at node '{node_id}'.")
            except DoesNotExist:
                # If not found, create a new checkpoint
                WorkflowCheckpoint.create(
                    id=uuid4(),
                    execution_id=execution_id,
                    node_id=node_id,
                    state=state,
                    timestamp=datetime.now() # Assuming datetime is imported
                )
                logger.debug(f"Created new checkpoint for execution '{execution_id}' at node '{node_id}'.")

    @staticmethod
    def load_checkpoint(execution_id: UUID) -> Optional[Dict[str, Any]]:
        """
        Loads the latest checkpoint for a given workflow execution.
        Returns the state of the latest checkpoint, or None if no checkpoints are found.
        """
        try:
            # Order by timestamp descending to get the latest checkpoint
            checkpoint = WorkflowCheckpoint.select().where(
                WorkflowCheckpoint.execution == execution_id
            ).order_by(WorkflowCheckpoint.timestamp.desc()).get()
            logger.debug(f"Loaded latest checkpoint for execution '{execution_id}' from node '{checkpoint.node_id}'.")
            return dict(checkpoint.state) # Return as a mutable dictionary
        except DoesNotExist:
            logger.info(f"No checkpoints found for execution '{execution_id}'.")
            return None

    @staticmethod
    def delete_checkpoints(execution_id: UUID) -> int:
        """
        Deletes all checkpoints associated with a given workflow execution.
        Returns the number of deleted checkpoints.
        """
        with db.atomic():
            deleted_count = WorkflowCheckpoint.delete().where(
                WorkflowCheckpoint.execution == execution_id
            ).execute()
            logger.info(f"Deleted {deleted_count} checkpoints for execution '{execution_id}'.")
            return deleted_count
