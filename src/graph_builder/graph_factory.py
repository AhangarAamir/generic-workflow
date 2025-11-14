import logging
from typing import Dict, Any
from langgraph.graph import StateGraph, END
from src.graph_builder.state_schema import WorkflowState
from src.graph_builder.node_factory import NodeFactory
from src.graph_builder.edge_factory import EdgeFactory

logger = logging.getLogger(__name__)

class GraphFactory:
    def build_graph(self, workflow_json: Dict[str, Any], agent_registry: Any, tool_registry: Any) -> StateGraph:
        """
        1. Create StateGraph with state schema from workflow
        2. Use NodeFactory to create nodes from workflow.nodes
        3. Use EdgeFactory to create edges from workflow.edges
        4. Add conditional routing based on conditions
        5. Set entry point and finish points
        6. Compile and return graph
        """
        workflow_name = workflow_json.get("name", "unknown_workflow")
        logger.info(f"Building LangGraph for workflow: {workflow_name}")

        # 1. Create StateGraph with state schema
        graph = StateGraph(WorkflowState)

        # Store node functions by their ID
        node_functions = {}
        for node_config in workflow_json.get("nodes", []):
            node_id = node_config["id"]
            node_type = node_config["type"]

            if node_type in ["entry", "exit"]:
                # Entry and Exit nodes are handled by LangGraph's API directly,
                # but we might want a placeholder function for consistency or logging.
                async def no_op_node(state: WorkflowState) -> WorkflowState:
                    logger.debug(f"No-op execution for node: {node_id} (Type: {node_type})")
                    return state
                node_functions[node_id] = no_op_node
            else:
                node_functions[node_id] = NodeFactory.create_node(node_config, agent_registry, tool_registry)
                graph.add_node(node_id, node_functions[node_id])

        # Identify entry and exit points
        entry_nodes = [node["id"] for node in workflow_json.get("nodes", []) if node.get("type") == "entry"]
        exit_nodes = [node["id"] for node in workflow_json.get("nodes", []) if node.get("type") == "exit"]

        if not entry_nodes:
            raise ValueError(f"Workflow '{workflow_name}' must have at least one 'entry' node.")
        if len(entry_nodes) > 1:
            logger.warning(f"Workflow '{workflow_name}' has multiple entry nodes: {entry_nodes}. Using the first one found: {entry_nodes[0]}.")
        
        first_entry_node_id = entry_nodes[0]
        graph.set_entry_point(first_entry_node_id)

        # 3. Use EdgeFactory to create edges and 4. Add conditional routing
        for edge_config in workflow_json.get("edges", []):
            from_node_id = edge_config["from"]
            to_node_id = edge_config["to"]
            condition = edge_config.get("condition")

            if condition:
                # Conditional edge
                # LangGraph's add_conditional_edges expects a mapping from condition result to next node ID
                # Our EdgeFactory returns a function that returns the condition_str if met.
                # We need to map that condition_str to the actual to_node_id.
                
                # First, ensure the 'from' node is added to the graph if it's not an entry/exit
                if from_node_id not in node_functions:
                    raise ValueError(f"Edge from '{from_node_id}' refers to an unknown node.")
                
                # LangGraph's add_conditional_edges requires a dictionary mapping condition output to next node.
                # We need to collect all conditional edges originating from a node.
                # This requires a slightly different approach than direct `add_edge` calls.
                pass # Handled below in a consolidated conditional edge block

            else:
                # Default edge
                if to_node_id in exit_nodes:
                    graph.add_edge(from_node_id, END)
                else:
                    graph.add_edge(from_node_id, to_node_id)
        
        # Consolidate conditional edges
        conditional_edges_map = {} # {from_node_id: {condition_str: to_node_id, ...}}
        for edge_config in workflow_json.get("edges", []):
            from_node_id = edge_config["from"]
            to_node_id = edge_config["to"]
            condition_str = edge_config.get("condition")

            if condition_str:
                if from_node_id not in conditional_edges_map:
                    conditional_edges_map[from_node_id] = {}
                conditional_edges_map[from_node_id][condition_str] = to_node_id
        
        for from_node_id, conditions in conditional_edges_map.items():
            # The callable for add_conditional_edges needs to return the key that matches one of the conditions
            # or a fallback. Our EdgeFactory.create_edge already provides this function.
            # We need to create a single function that combines all conditions for a given from_node.
            
            # This is a simplified approach. A more complex scenario might need a single decision node
            # that evaluates multiple conditions and returns a single outcome.
            # For now, we assume each conditional edge has a unique condition string.

            # Create a router function for this node
            def router_function(state: WorkflowState, current_from_node_id=from_node_id, conditions_map=conditions) -> str:
                logger.debug(f"Routing from node: {current_from_node_id}")
                for cond_str, target_node_id in conditions_map.items():
                    # Re-use the logic from EdgeFactory's condition_function
                    # This is a bit redundant, but ensures consistency with condition parsing
                    decision_result = state.get("data", {}).get("decision_result")
                    if decision_result == cond_str:
                        logger.debug(f"Condition '{cond_str}' met. Routing to '{target_node_id}'.")
                        return cond_str # Return the condition string as the key
                logger.debug(f"No condition met for node {current_from_node_id}. Falling through.")
                return "__no_match__" # Fallback if no condition is met

            # Map condition strings to target node IDs, replacing exit nodes with END
            mapped_conditions = {
                cond_str: (target_node_id if target_node_id not in exit_nodes else END)
                for cond_str, target_node_id in conditions.items()
            }
            
            graph.add_conditional_edges(
                from_node_id,
                router_function,
                mapped_conditions
            )

        # 5. Set finish points
        for exit_node_id in exit_nodes:
            # If an exit node is not already connected via a conditional edge, add a direct finish.
            # LangGraph handles `END` as a special node.
            # If an edge points to an exit node, it should be mapped to END.
            pass # Already handled in add_edge and mapped_conditions

        # 6. Compile and return graph
        compiled_graph = graph.compile()
        logger.info(f"LangGraph for workflow '{workflow_name}' compiled successfully.")
        return compiled_graph
