import json
import logging
from typing import Dict, Any, List, Tuple

logger = logging.getLogger(__name__)

class WorkflowValidator:
    def __init__(self, tools_metadata_path: str = "config/tools_metadata.json"):
        self.available_tools_metadata = self._load_tools_metadata(tools_metadata_path)

    def _load_tools_metadata(self, path: str) -> Dict[str, Any]:
        with open(path, 'r') as f:
            return json.load(f)

    def validate(self, workflow_json: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Validate workflow JSON:
        1. Schema validation (required fields)
        2. Node validation (valid agent types, tools exist)
        3. Edge validation (from/to nodes exist)
        4. Logic validation (no circular dependencies without exit condition)
        5. Tool validation (all tools in config)
        
        Returns (is_valid, list_of_errors)
        """
        errors = []
        is_valid = True

        # 1. Schema validation (basic required fields)
        required_workflow_fields = ["name", "description", "nodes", "edges"]
        for field in required_workflow_fields:
            if field not in workflow_json:
                errors.append(f"Missing required workflow field: '{field}'")
                is_valid = False
        if not is_valid:
            return False, errors

        nodes_by_id = {node["id"]: node for node in workflow_json.get("nodes", [])}
        node_ids = set(nodes_by_id.keys())

        # 2. Node validation
        for node in workflow_json.get("nodes", []):
            node_id = node.get("id")
            node_type = node.get("type")

            if not node_id:
                errors.append("Node is missing 'id'.")
                is_valid = False
                continue

            if node_type not in ["entry", "exit", "agent", "tool"]:
                errors.append(f"Node '{node_id}' has invalid type: '{node_type}'.")
                is_valid = False

            if node_type == "agent":
                if "agent_type" not in node:
                    errors.append(f"Agent node '{node_id}' is missing 'agent_type'.")
                    is_valid = False
                # TODO: Add validation for actual agent types from a registry
            elif node_type == "tool":
                if "tool_type" not in node:
                    errors.append(f"Tool node '{node_id}' is missing 'tool_type'.")
                    is_valid = False
                if "tool_function" not in node:
                    errors.append(f"Tool node '{node_id}' is missing 'tool_function'.")
                    is_valid = False
                
                # 5. Tool validation (check if tool and function exist in metadata)
                tool_type = node.get("tool_type")
                tool_function = node.get("tool_function")
                found_tool = False
                for tool_meta in self.available_tools_metadata.get("tools", []):
                    if tool_meta["name"] == tool_type:
                        found_tool = True
                        if tool_function not in tool_meta.get("functions", []):
                            errors.append(f"Tool node '{node_id}' uses unknown function '{tool_function}' for tool '{tool_type}'.")
                            is_valid = False
                        break
                if not found_tool and tool_type:
                    errors.append(f"Tool node '{node_id}' uses unknown tool type '{tool_type}'.")
                    is_valid = False

        # 3. Edge validation
        for edge in workflow_json.get("edges", []):
            from_node = edge.get("from")
            to_node = edge.get("to")

            if from_node not in node_ids:
                errors.append(f"Edge 'from' node '{from_node}' does not exist.")
                is_valid = False
            if to_node not in node_ids:
                errors.append(f"Edge 'to' node '{to_node}' does not exist.")
                is_valid = False
            
            # Ensure 'entry' node has no incoming edges and 'exit' node has no outgoing edges
            if from_node and nodes_by_id.get(from_node, {}).get("type") == "exit":
                errors.append(f"Exit node '{from_node}' cannot have outgoing edges.")
                is_valid = False
            if to_node and nodes_by_id.get(to_node, {}).get("type") == "entry":
                errors.append(f"Entry node '{to_node}' cannot have incoming edges.")
                is_valid = False

        # 4. Logic validation (simple check for circular dependencies without exit condition)
        # This is a simplified check. A full cycle detection would be more complex.
        # For now, ensure there's at least one 'entry' and one 'exit' node.
        entry_nodes = [node for node in workflow_json.get("nodes", []) if node.get("type") == "entry"]
        exit_nodes = [node for node in workflow_json.get("nodes", []) if node.get("type") == "exit"]

        if not entry_nodes:
            errors.append("Workflow must have at least one 'entry' node.")
            is_valid = False
        if not exit_nodes:
            errors.append("Workflow must have at least one 'exit' node.")
            is_valid = False
        
        # Basic check for unreachable nodes (nodes without incoming edges, except entry)
        reachable_nodes = set()
        for entry_node in entry_nodes:
            reachable_nodes.add(entry_node["id"])
        
        # Simple forward pass to find reachable nodes
        queue = [node_id for node_id in node_ids if nodes_by_id[node_id].get("type") == "entry"]
        visited = set(queue)

        while queue:
            current_node_id = queue.pop(0)
            for edge in workflow_json.get("edges", []):
                if edge["from"] == current_node_id and edge["to"] not in visited:
                    visited.add(edge["to"])
                    queue.append(edge["to"])
        
        unreachable = node_ids - visited
        if unreachable:
            errors.append(f"Unreachable nodes detected: {', '.join(unreachable)}. All nodes must be reachable from an entry point.")
            is_valid = False


        return is_valid, errors
