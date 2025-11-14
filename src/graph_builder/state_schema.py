from typing import TypedDict, List, Any, Dict

class WorkflowState(TypedDict):
    """
    Represents the state of a workflow execution.
    This is passed between nodes in the LangGraph.
    """
    workflow_id: str
    execution_id: str
    entity_id: str
    current_node: str
    status: str
    data: Dict[str, Any] # General purpose data store for agents/tools
    errors: List[str]
    history: List[Dict[str, Any]] # To track node execution history
