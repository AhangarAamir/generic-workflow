import logging
from typing import Dict, Any, Optional
from datetime import datetime # Import datetime
from src.agents.base_agent import BaseAgent
from src.graph_builder.state_schema import WorkflowState
from src.tools.crm_tool import CRMTool # Anticipate this import

logger = logging.getLogger(__name__)

class CRMAgent(BaseAgent):
    """
    Agent responsible for interacting with CRM systems (Zoho, HubSpot, Salesforce).
    It can update lead fields, create tasks, and log activities.
    """
    async def execute(self, state: WorkflowState) -> Dict[str, Any]:
        """
        1. Get lead_id from state
        2. Build update payload from config.update_fields
        3. Call crm_tool.update_lead()
        4. Log activity if config.log_activity
        5. Update state with crm_updated timestamp
        6. Return updated state
        """
        logger.info(f"CRMAgent executing for workflow_id: {state['workflow_id']}, entity_id: {state['entity_id']}")
        updated_state = state.copy()
        crm_config = self.config.get("crm_config", {})
        
        lead_id = state.get("data", {}).get("lead_id")
        if not lead_id:
            error_msg = "Lead ID not found in state for CRMAgent."
            logger.error(error_msg)
            updated_state["errors"].append(error_msg)
            updated_state["status"] = "failed"
            return dict(updated_state)

        crm_tool_instance: Optional[CRMTool] = None
        for tool in self.tools:
            if isinstance(tool, CRMTool):
                crm_tool_instance = tool
                break
        
        if not crm_tool_instance:
            error_msg = "CRMTool not bound to CRMAgent."
            logger.error(error_msg)
            updated_state["errors"].append(error_msg)
            updated_state["status"] = "failed"
            return dict(updated_state)

        try:
            # 2. Build update payload from config.update_fields
            update_fields = crm_config.get("update_fields")
            if update_fields:
                logger.info(f"Updating CRM lead '{lead_id}' with fields: {update_fields}")
                await crm_tool_instance.update_lead(lead_id=lead_id, fields=update_fields)
                updated_state["data"]["crm_updated"] = True
                updated_state["data"]["crm_last_update_at"] = datetime.now().isoformat() # Assuming datetime is imported
            
            # 4. Log activity if config.log_activity
            log_activity_config = crm_config.get("log_activity")
            if log_activity_config:
                activity_data = log_activity_config.get("activity_data", {"type": "workflow_activity", "description": "Workflow executed."})
                logger.info(f"Logging activity for CRM lead '{lead_id}': {activity_data}")
                await crm_tool_instance.log_activity(lead_id=lead_id, activity=activity_data)
                updated_state["data"]["crm_activity_logged"] = True

            # Create task if specified
            create_task_config = crm_config.get("create_task")
            if create_task_config:
                task_data = create_task_config.get("task_data", {"subject": "Follow-up task", "priority": "medium"})
                logger.info(f"Creating task for CRM lead '{lead_id}': {task_data}")
                await crm_tool_instance.create_task(lead_id=lead_id, task_data=task_data)
                updated_state["data"]["crm_task_created"] = True

            updated_state["status"] = "running" # Still running, just this step completed

        except Exception as e:
            logger.error(f"Failed to interact with CRM for lead '{lead_id}': {e}")
            updated_state["errors"].append(f"CRMAgent: CRM interaction failed: {str(e)}")
            updated_state["status"] = "failed"
        
        return dict(updated_state)
