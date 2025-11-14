import logging
from typing import Dict, Any, List, Optional
from langchain_anthropic import ChatAnthropic
from langchain_core.tools import BaseTool
from src.core.config import settings
from src.graph_builder.state_schema import WorkflowState

logger = logging.getLogger(__name__)

class BaseAgent:
    """
    Base class for all agents in the workflow framework.
    Handles LLM initialization and tool binding.
    """
    def __init__(self, agent_config: Dict[str, Any]):
        self.config = agent_config
        self.llm = ChatAnthropic(model_name="claude-sonnet-3.5-20240620", timeout=None, stop=None)
        self.tools: List[BaseTool] = []
        # AgentExecutor will be integrated later if needed for complex agent types

    def bind_tools(self, tools: List[BaseTool]):
        """Bind tools to the agent."""
        self.tools = tools
        logger.info(f"Tools bound to agent {self.__class__.__name__}: {[tool.name for tool in tools]}")

    async def execute(self, state: WorkflowState) -> Dict[str, Any]:
        """
        Execute agent logic and return updated state.
        This method should be overridden by subclasses.
        """
        raise NotImplementedError("Subclasses must implement the 'execute' method.")
