import logging
from typing import Dict, Any, Callable
from src.graph_builder.state_schema import WorkflowState

logger = logging.getLogger(__name__)

class EdgeFactory:
    @staticmethod
    def create_edge(edge_config: Dict[str, Any]) -> Callable[[WorkflowState], str] | str:
        """
        Create an edge based on its type: default (simple string) or conditional (function).
        For conditional edges, it parses the condition and creates a condition function.
        """
        from_node = edge_config["from"]
        to_node = edge_config["to"]
        condition_str = edge_config.get("condition")

        if condition_str:
            # This is a conditional edge. We need to create a function.
            # The condition string will be used as the key for the next node.
            # The function should return the 'to' node ID if the condition is met,
            # or another string (e.g., 'default_next_node') if not.
            # For now, let's assume the condition string directly maps to a path.
            # A more robust solution would parse a more complex condition expression.

            # Example: condition_str could be "positive_response" or "negative_response"
            # The graph factory will map these strings to actual node IDs.
            # The function should return the name of the condition that was met.

            def condition_function(state: WorkflowState) -> str:
                logger.debug(f"Evaluating condition for edge from '{from_node}' to '{to_node}' with condition '{condition_str}'")
                # This is a placeholder. Real conditions would evaluate state.data
                # For example, if state.data has a 'decision' key
                # if state.get("data", {}).get("decision") == condition_str:
                #     return condition_str
                # return "default_next_path" # Or some other fallback

                # For now, we'll assume the decision agent sets a specific key in state.data
                # and this condition_str matches a value in that key.
                # Let's assume a 'decision_result' in state.data
                decision_result = state.get("data", {}).get("decision_result")
                if decision_result == condition_str:
                    logger.debug(f"Condition '{condition_str}' met. Routing to '{to_node}'.")
                    return condition_str # This string will be used by LangGraph to find the next node
                
                # If the condition is not met, LangGraph will try other edges or the default
                logger.debug(f"Condition '{condition_str}' not met.")
                return "__no_match__" # Special value to indicate no match for this specific condition

            return condition_function
        else:
            # This is a default edge, simply return the target node ID
            return to_node
