import logging
from typing import Dict, Any, Optional, Type
from langchain_core.tools import BaseTool as LangchainBaseTool
from pydantic import BaseModel # Import BaseModel for args_schema

logger = logging.getLogger(__name__)

class BaseCustomTool(LangchainBaseTool):
    """
    Base class for custom tools in the workflow framework.
    Inherits from LangChain's BaseTool to ensure compatibility.
    """
    name: str = "base_custom_tool"
    description: str = "Base custom tool for workflow automation."
    # args_schema: Optional[Type[BaseModel]] = None # Handled by LangChain's BaseTool

    def __init__(self, tool_config: Dict[str, Any]):
        super().__init__()
        self.config = tool_config
        logger.info(f"Initialized custom tool: {self.name} with config: {self.config}")

    def _run(self, *args: Any, **kwargs: Any) -> Any:
        """Synchronous execution - not typically used for async workflows."""
        raise NotImplementedError("Synchronous execution is not implemented for this tool.")
    
    async def _arun(self, *args: Any, **kwargs: Any) -> Any:
        """Asynchronous execution of the tool."""
        raise NotImplementedError("Asynchronous execution must be implemented by subclasses.")
