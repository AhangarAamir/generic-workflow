import logging
from typing import Dict, Any, Optional, List
from uuid import UUID, uuid4
from src.core.database import Workflow, db
from peewee import DoesNotExist

logger = logging.getLogger(__name__)

class WorkflowRepository:
    @staticmethod
    def create_workflow(name: str, description: str, json_definition: Dict[str, Any], workflow_type: str = "generated") -> Workflow:
        """
        Creates a new workflow in the database.
        """
        with db.atomic():
            workflow = Workflow.create(
                id=uuid4(),
                name=name,
                description=description,
                json_definition=json_definition,
                type=workflow_type,
                status="draft"
            )
            logger.info(f"Workflow '{name}' created with ID: {workflow.id}")
            return workflow

    @staticmethod
    def get_workflow_by_id(workflow_id: UUID) -> Optional[Workflow]:
        """
        Retrieves a workflow by its ID.
        """
        try:
            workflow = Workflow.get(Workflow.id == workflow_id)
            return workflow
        except DoesNotExist:
            logger.warning(f"Workflow with ID '{workflow_id}' not found.")
            return None

    @staticmethod
    def get_workflow_by_name(name: str) -> Optional[Workflow]:
        """
        Retrieves a workflow by its name.
        """
        try:
            workflow = Workflow.get(Workflow.name == name)
            return workflow
        except DoesNotExist:
            logger.warning(f"Workflow with name '{name}' not found.")
            return None

    @staticmethod
    def list_workflows(status: Optional[str] = None) -> List[Workflow]:
        """
        Lists all workflows, optionally filtered by status.
        """
        query = Workflow.select()
        if status:
            query = query.where(Workflow.status == status)
        return list(query)

    @staticmethod
    def update_workflow(workflow_id: UUID, **kwargs) -> Optional[Workflow]:
        """
        Updates an existing workflow.
        Allowed fields to update: name, description, json_definition, type, status.
        """
        with db.atomic():
            try:
                workflow = Workflow.get(Workflow.id == workflow_id)
                for key, value in kwargs.items():
                    if hasattr(workflow, key):
                        setattr(workflow, key, value)
                workflow.save()
                logger.info(f"Workflow '{workflow_id}' updated.")
                return workflow
            except DoesNotExist:
                logger.warning(f"Workflow with ID '{workflow_id}' not found for update.")
                return None

    @staticmethod
    def delete_workflow(workflow_id: UUID) -> bool:
        """
        Deletes a workflow by its ID.
        """
        with db.atomic():
            try:
                workflow = Workflow.get(Workflow.id == workflow_id)
                workflow.delete_instance()
                logger.info(f"Workflow '{workflow_id}' deleted.")
                return True
            except DoesNotExist:
                logger.warning(f"Workflow with ID '{workflow_id}' not found for deletion.")
                return False
