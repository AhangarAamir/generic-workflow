import logging
import asyncio
from typing import Callable, Dict, Any, Awaitable
from datetime import datetime
from src.graph_builder.state_schema import WorkflowState

logger = logging.getLogger(__name__)

class NodeFactory:
    @staticmethod
    def create_node(node_config: Dict[str, Any], agent_registry: Any, tool_registry: Any) -> Callable[[WorkflowState], Awaitable[WorkflowState]]:
        """
        Create an executable node function from node configuration.
        This function will execute the agent or tool and update the workflow state.
        """
        node_id = node_config["id"]
        node_type = node_config["type"]
        config = node_config.get("config", {})

        async def execute_node(state: WorkflowState) -> WorkflowState:
            logger.info(f"Executing node: {node_id} (Type: {node_type})")
            updated_state = state.copy()
            updated_state["current_node"] = node_id
            updated_state["history"].append({"node_id": node_id, "status": "started", "timestamp": datetime.now().isoformat()})

            try:
                if node_type == "agent":
                    agent_type = node_config.get("agent_type")
                    if not agent_type:
                        raise ValueError(f"Agent type not specified for node '{node_id}'.")
                    
                    agent_instance = agent_registry.get_agent(agent_type, config)
                    if not agent_instance:
                        raise ValueError(f"Unknown agent type '{agent_type}' for node '{node_id}'.")
                    
                    # Bind tools to the agent if specified in config or globally
                    # For now, we'll assume tools are bound globally or within the agent's init
                    # A more sophisticated approach would involve dynamic tool binding based on workflow config
                    
                    result_state = await agent_instance.execute(updated_state)
                    updated_state.update(result_state) # Agents return partial state updates

                elif node_type == "tool":
                    tool_type = node_config.get("tool_type")
                    tool_function_name = node_config.get("tool_function")
                    if not tool_type or not tool_function_name:
                        raise ValueError(f"Tool type or function not specified for node '{node_id}'.")
                    
                    tool_instance = tool_registry.get_tool(tool_type, config)
                    if not tool_instance:
                        raise ValueError(f"Unknown tool type '{tool_type}' for node '{node_id}'.")
                    
                    tool_function = getattr(tool_instance, tool_function_name, None)
                    if not tool_function or not asyncio.iscoroutinefunction(tool_function):
                        raise ValueError(f"Tool '{tool_type}' has no async function '{tool_function_name}'.")
                    
                    # Assuming tool functions take state.data as arguments and return a dict
                    # The tool's config can also provide arguments
                    tool_args = {**updated_state.get("data", {}), **config.get("parameters", {})}
                    tool_result = await tool_function(**tool_args)
                    
                    # Update state with tool results, typically under a key related to the tool/node
                    updated_state["data"][f"{node_id}_result"] = tool_result

                elif node_type in ["entry", "exit"]:
                    # Entry and Exit nodes typically don't perform actions, just manage flow
                    pass
                else:
                    raise ValueError(f"Unsupported node type: '{node_type}' for node '{node_id}'.")

                updated_state["history"].append({"node_id": node_id, "status": "completed", "timestamp": datetime.now().isoformat()})
                return updated_state

            except Exception as e:
                logger.error(f"Error executing node '{node_id}': {e}")
                updated_state["status"] = "failed"
                updated_state["errors"].append(f"Node '{node_id}' failed: {str(e)}")
                updated_state["history"].append({"node_id": node_id, "status": "failed", "timestamp": datetime.now().isoformat(), "error": str(e)})
                # Depending on error handling strategy, we might re-raise or return state
                raise # Re-raise to propagate failure in LangGraph

        return execute_node
