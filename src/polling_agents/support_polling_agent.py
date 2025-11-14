import logging
from typing import Dict, Any, List
from uuid import UUID
from src.polling_agents.base_polling_agent import BasePollingAgent
from src.core.config import settings
from src.core.database import Workflow, WorkflowExecution
from src.workflow_generation.workflow_repository import WorkflowRepository
from src.execution.workflow_executor import WorkflowExecutor

logger = logging.getLogger(__name__)

class SupportPollingAgent(BasePollingAgent):
    """
    Polling agent responsible for monitoring support ticket systems
    for new or updated tickets that match predefined workflow trigger conditions.
    """
    def __init__(self, config: Dict[str, Any], workflow_executor: WorkflowExecutor):
        super().__init__(config)
        self.workflow_executor = workflow_executor
        self.interval = settings.SUPPORT_POLLING_INTERVAL # Override with specific setting

    async def poll(self):
        """
        1. Get assigned workflows from workflow_repository that are 'active' and have trigger conditions.
        2. For each workflow:
           a. Build query from workflow.trigger_conditions.
           b. Query support ticket platform for matching tickets.
           c. For each ticket:
              - Check if workflow already executed for this ticket.
              - If not, add to execution queue (trigger workflow executor).
        """
        logger.info("SupportPollingAgent: Starting Support poll cycle.")
        
        active_workflows = WorkflowRepository.list_workflows(status="active")
        
        for workflow in active_workflows:
            if not workflow.json_definition or "trigger_conditions" not in workflow.json_definition:
                logger.debug(f"Workflow '{workflow.name}' (ID: {workflow.id}) has no trigger conditions or invalid definition. Skipping.")
                continue

            trigger_conditions = dict(workflow.json_definition).get("trigger_conditions", {})
            logger.info(f"Polling for workflow '{workflow.name}' with conditions: {trigger_conditions}")

            try:
                # Simulate fetching support tickets that match a condition
                # In a real scenario, this would involve API calls to support platforms
                # and translating trigger_conditions into platform-specific queries.
                simulated_tickets = [
                    {"id": "ticket_A1", "subject": "Urgent Issue", "status": "New", "priority": "High", "customer_email": "customer1@example.com"},
                    {"id": "ticket_B2", "subject": "General Inquiry", "status": "Open", "priority": "Medium", "customer_email": "customer2@example.com"},
                ]
                
                matching_tickets = []
                for ticket in simulated_tickets:
                    # Simple condition matching for simulation
                    if trigger_conditions.get("status") == ticket.get("status") and \
                       trigger_conditions.get("priority") == ticket.get("priority"):
                        matching_tickets.append(ticket)

                if not matching_tickets:
                    logger.info(f"No new support tickets matching conditions for workflow '{workflow.name}'.")
                    continue

                for ticket_data in matching_tickets:
                    entity_id = ticket_data["id"] # Use ticket ID as entity ID
                    
                    already_executed = WorkflowExecution.select().where(
                        (WorkflowExecution.workflow == workflow) & 
                        (WorkflowExecution.entity_id == entity_id)
                    ).exists()

                    if not already_executed:
                        logger.info(f"New support ticket '{entity_id}' found for workflow '{workflow.name}'. Triggering execution.")
                        await self.workflow_executor.execute(
                            workflow_id=UUID(str(workflow.id)),
                            entity_data={"ticket_id": entity_id, **ticket_data} # Pass ticket data to initial state
                        )
                    else:
                        logger.debug(f"Workflow '{workflow.name}' already executed for ticket '{entity_id}'. Skipping.")

            except Exception as e:
                logger.error(f"Error processing workflow '{workflow.name}' during Support poll: {e}", exc_info=True)
        
        logger.info("SupportPollingAgent: Support poll cycle completed.")
