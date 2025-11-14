import asyncio
import logging
from typing import Dict, Any, List
from src.polling_agents.base_polling_agent import BasePollingAgent
from src.polling_agents.crm_polling_agent import CRMPollingAgent
from src.polling_agents.marketing_polling_agent import MarketingPollingAgent
from src.polling_agents.support_polling_agent import SupportPollingAgent
from src.execution.workflow_executor import WorkflowExecutor
from src.tools.crm_tool import CRMTool # Needed for CRMPollingAgent initialization

logger = logging.getLogger(__name__)

class PollingScheduler:
    """
    Manages and schedules all active polling agents.
    Starts and stops polling loops for various data sources.
    """
    def __init__(self, workflow_executor: WorkflowExecutor, crm_tool: CRMTool):
        self.workflow_executor = workflow_executor
        self.crm_tool = crm_tool
        self.polling_agents: Dict[str, BasePollingAgent] = {}
        self._initialize_polling_agents()
        self.running_tasks: List[asyncio.Task] = []

    def _initialize_polling_agents(self):
        """Initializes all known polling agents."""
        # Configuration for each agent can come from settings or a dedicated config file
        # For now, we pass an empty dict, assuming agents pull config from settings
        self.polling_agents["crm_polling_agent"] = CRMPollingAgent({}, self.workflow_executor, self.crm_tool)
        self.polling_agents["marketing_polling_agent"] = MarketingPollingAgent({}, self.workflow_executor)
        self.polling_agents["support_polling_agent"] = SupportPollingAgent({}, self.workflow_executor)
        logger.info(f"Initialized polling agents: {list(self.polling_agents.keys())}")

    async def start_all_agents(self):
        """Starts all registered polling agents concurrently."""
        logger.info("Starting all polling agents...")
        for agent_type, agent_instance in self.polling_agents.items():
            task = asyncio.create_task(agent_instance.start(), name=f"polling_task_{agent_type}")
            self.running_tasks.append(task)
            logger.info(f"Scheduled polling task for {agent_type}.")
        
        # Optionally, wait for all tasks to complete (e.g., if running indefinitely)
        # await asyncio.gather(*self.running_tasks)

    def stop_all_agents(self):
        """Stops all running polling agents."""
        logger.info("Stopping all polling agents...")
        for agent_instance in self.polling_agents.values():
            agent_instance.stop()
        
        for task in self.running_tasks:
            if not task.done():
                task.cancel()
        self.running_tasks = []
        logger.info("All polling agents stopped.")
