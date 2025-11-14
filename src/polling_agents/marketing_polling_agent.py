import logging
from typing import Dict, Any, List
from uuid import UUID
from src.polling_agents.base_polling_agent import BasePollingAgent
from src.core.config import settings
from src.core.database import Workflow, WorkflowExecution
from src.workflow_generation.workflow_repository import WorkflowRepository
from src.execution.workflow_executor import WorkflowExecutor

logger = logging.getLogger(__name__)

class MarketingPollingAgent(BasePollingAgent):
    """
    Polling agent responsible for monitoring marketing campaigns or platforms
    for new events (e.g., form submissions, campaign engagement) that match
    predefined workflow trigger conditions.
    """
    def __init__(self, config: Dict[str, Any], workflow_executor: WorkflowExecutor):
        super().__init__(config)
        self.workflow_executor = workflow_executor
        self.interval = settings.MARKETING_POLLING_INTERVAL # Override with specific setting

    async def poll(self):
        """
        1. Get assigned workflows from workflow_repository that are 'active' and have trigger conditions.
        2. For each workflow:
           a. Build query from workflow.trigger_conditions.
           b. Query marketing platform for matching events.
           c. For each event:
              - Check if workflow already executed for this event.
              - If not, add to execution queue (trigger workflow executor).
        """
        logger.info("MarketingPollingAgent: Starting Marketing poll cycle.")
        
        active_workflows = WorkflowRepository.list_workflows(status="active")
        
        for workflow in active_workflows:
            if not workflow.json_definition or "trigger_conditions" not in workflow.json_definition:
                logger.debug(f"Workflow '{workflow.name}' (ID: {workflow.id}) has no trigger conditions or invalid definition. Skipping.")
                continue

            trigger_conditions = workflow.json_definition.get("trigger_conditions", {})
            logger.info(f"Polling for workflow '{workflow.name}' with conditions: {trigger_conditions}")

            try:
                # Simulate fetching marketing events that match a condition
                # In a real scenario, this would involve API calls to marketing platforms
                # and translating trigger_conditions into platform-specific queries.
                simulated_events = [
                    {"id": "event_001", "type": "Form Submission", "campaign": "Summer Promo", "email": "user1@example.com"},
                    {"id": "event_002", "type": "Ad Click", "campaign": "Winter Sale", "email": "user2@example.com"},
                ]
                
                matching_events = []
                for event in simulated_events:
                    # Simple condition matching for simulation
                    if trigger_conditions.get("type") == event.get("type") and \
                       trigger_conditions.get("campaign") == event.get("campaign"):
                        matching_events.append(event)

                if not matching_events:
                    logger.info(f"No new marketing events matching conditions for workflow '{workflow.name}'.")
                    continue

                for event_data in matching_events:
                    entity_id = event_data["id"] # Use event ID as entity ID
                    
                    already_executed = WorkflowExecution.select().where(
                        (WorkflowExecution.workflow == workflow) & 
                        (WorkflowExecution.entity_id == entity_id)
                    ).exists()

                    if not already_executed:
                        logger.info(f"New marketing event '{entity_id}' found for workflow '{workflow.name}'. Triggering execution.")
                        await self.workflow_executor.execute(
                            workflow_id=UUID(str(workflow.id)),
                            entity_data={"event_id": entity_id, **event_data} # Pass event data to initial state
                        )
                    else:
                        logger.debug(f"Workflow '{workflow.name}' already executed for event '{entity_id}'. Skipping.")

            except Exception as e:
                logger.error(f"Error processing workflow '{workflow.name}' during Marketing poll: {e}", exc_info=True)
        
        logger.info("MarketingPollingAgent: Marketing poll cycle completed.")
