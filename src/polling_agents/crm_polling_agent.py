import logging
from typing import Dict, Any, List
from uuid import UUID
from src.polling_agents.base_polling_agent import BasePollingAgent
from src.core.config import settings
from src.core.database import Workflow, WorkflowExecution, Lead
from src.workflow_generation.workflow_repository import WorkflowRepository
from src.tools.crm_tool import CRMTool # Assuming CRMTool is available for direct use
from src.execution.workflow_executor import WorkflowExecutor

logger = logging.getLogger(__name__)

class CRMPollingAgent(BasePollingAgent):
    """
    Polling agent responsible for monitoring CRM systems for new leads or updates
    that match predefined workflow trigger conditions.
    """
    def __init__(self, config: Dict[str, Any], workflow_executor: WorkflowExecutor, crm_tool: CRMTool):
        super().__init__(config)
        self.workflow_executor = workflow_executor
        self.crm_tool = crm_tool # Inject CRMTool instance
        self.interval = settings.CRM_POLLING_INTERVAL # Override with specific setting

    async def poll(self):
        """
        1. Get assigned workflows from workflow_repository that are 'active' and have trigger conditions.
        2. For each workflow:
           a. Build query from workflow.trigger_conditions.
           b. Query CRM (using crm_tool) for matching leads.
           c. For each lead:
              - Check if workflow already executed for this lead.
              - If not, add to execution queue (trigger workflow executor).
        """
        logger.info("CRMPollingAgent: Starting CRM poll cycle.")
        
        # 1. Get active workflows with trigger conditions
        active_workflows = WorkflowRepository.list_workflows(status="active")
        
        for workflow in active_workflows:
            if not workflow.json_definition or "trigger_conditions" not in workflow.json_definition:
                logger.debug(f"Workflow '{workflow.name}' (ID: {workflow.id}) has no trigger conditions or invalid definition. Skipping.")
                continue

            trigger_conditions = workflow.json_definition.get("trigger_conditions", {})
            logger.info(f"Polling for workflow '{workflow.name}' with conditions: {trigger_conditions}")

            try:
                # 2b. Query CRM database for matching leads (simplified for now)
                # In a real scenario, trigger_conditions would be translated into CRM API queries.
                # For demonstration, let's assume a simple "get_leads_by_status" or similar.
                # The CRMTool would need a method like `search_leads(conditions: Dict)`.
                # For now, we'll simulate finding leads.
                
                # Example: Simulate fetching leads that match a condition
                # This part needs to be dynamic based on `trigger_conditions`
                # For now, let's assume trigger_conditions might specify a 'status' to look for.
                
                # This is a placeholder for actual CRM querying logic
                # The CRMTool would need a more generic search method.
                # For now, we'll just simulate a list of leads.
                
                # Example: If trigger_conditions = {"status": "New Lead"}
                # We would call crm_tool.search_leads(trigger_conditions)
                
                # Simulating leads for demonstration
                simulated_leads = [
                    {"id": "lead_123", "name": "John Doe", "email": "john.doe@example.com", "status": "New Lead"},
                    {"id": "lead_456", "name": "Jane Smith", "email": "jane.smith@example.com", "status": "New Lead"},
                ]
                
                matching_leads = []
                # Simple condition matching for simulation
                for lead in simulated_leads:
                    # This logic needs to be robust for real trigger_conditions
                    # For example, if trigger_conditions = {"status": "New Lead"}
                    if trigger_conditions.get("status") == lead.get("status"):
                        matching_leads.append(lead)

                if not matching_leads:
                    logger.info(f"No new leads matching conditions for workflow '{workflow.name}'.")
                    continue

                for lead_data in matching_leads:
                    entity_id = lead_data["id"]
                    
                    # 2c. Check if workflow already executed for this lead
                    # We need to check WorkflowExecution table for this workflow_id and entity_id
                    already_executed = WorkflowExecution.select().where(
                        (WorkflowExecution.workflow == workflow) & 
                        (WorkflowExecution.entity_id == entity_id)
                    ).exists()

                    if not already_executed:
                        logger.info(f"New lead '{entity_id}' found for workflow '{workflow.name}'. Triggering execution.")
                        # 3. Trigger workflow executor for queued items
                        # The executor will handle initializing state and running the graph
                        await self.workflow_executor.execute(
                            workflow_id=UUID(str(workflow.id)), # Ensure UUID type
                            entity_data={"lead_id": entity_id, **lead_data} # Pass lead data to initial state
                        )
                    else:
                        logger.debug(f"Workflow '{workflow.name}' already executed for lead '{entity_id}'. Skipping.")

            except Exception as e:
                logger.error(f"Error processing workflow '{workflow.name}' during CRM poll: {e}", exc_info=True)
        
        logger.info("CRMPollingAgent: CRM poll cycle completed.")
