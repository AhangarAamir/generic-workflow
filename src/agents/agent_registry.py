import logging
from typing import Dict, Any, Type, Optional
from src.agents.base_agent import BaseAgent
from src.agents.email_agent import EmailAgent
from src.agents.crm_agent import CRMAgent
from src.agents.analysis_agent import AnalysisAgent
from src.agents.decision_agent import DecisionAgent

logger = logging.getLogger(__name__)

class AgentRegistry:
    """
    A registry for all available agent types.
    Allows dynamic retrieval of agent instances based on their type.
    """
    def __init__(self):
        self._agents: Dict[str, Type[BaseAgent]] = {
            "email_agent": EmailAgent,
            "crm_agent": CRMAgent,
            "analysis_agent": AnalysisAgent,
            "decision_agent": DecisionAgent,
            # Add other agents here as they are implemented
        }

    def register_agent(self, agent_type: str, agent_class: Type[BaseAgent]):
        """Registers a new agent type with the registry."""
        if agent_type in self._agents:
            logger.warning(f"Agent type '{agent_type}' already registered. Overwriting.")
        self._agents[agent_type] = agent_class
        logger.info(f"Agent type '{agent_type}' registered.")

    def get_agent(self, agent_type: str, config: Dict[str, Any]) -> Optional[BaseAgent]:
        """
        Retrieves an instance of the specified agent type.
        Returns None if the agent type is not found.
        """
        agent_class = self._agents.get(agent_type)
        if agent_class:
            logger.debug(f"Retrieving instance of agent type: {agent_type}")
            return agent_class(config)
        logger.error(f"Agent type '{agent_type}' not found in registry.")
        return None
