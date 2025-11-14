import logging
from typing import Dict, Any, Type, Optional
from src.tools.base_tool import BaseCustomTool
from src.tools.email_tool import EmailTool
from src.tools.crm_tool import CRMTool
# Import other tools as they are implemented

logger = logging.getLogger(__name__)

class ToolRegistry:
    """
    A registry for all available tool types.
    Allows dynamic retrieval of tool instances based on their type.
    """
    def __init__(self):
        self._tools: Dict[str, Type[BaseCustomTool]] = {
            "email_tool": EmailTool,
            "crm_tool": CRMTool,
            # Add other tools here as they are implemented
        }

    def register_tool(self, tool_type: str, tool_class: Type[BaseCustomTool]):
        """Registers a new tool type with the registry."""
        if tool_type in self._tools:
            logger.warning(f"Tool type '{tool_type}' already registered. Overwriting.")
        self._tools[tool_type] = tool_class
        logger.info(f"Tool type '{tool_type}' registered.")

    def get_tool(self, tool_type: str, config: Dict[str, Any]) -> Optional[BaseCustomTool]:
        """
        Retrieves an instance of the specified tool type.
        Returns None if the tool type is not found.
        """
        tool_class = self._tools.get(tool_type)
        if tool_class:
            logger.debug(f"Retrieving instance of tool type: {tool_type}")
            return tool_class(config)
        logger.error(f"Tool type '{tool_type}' not found in registry.")
        return None
