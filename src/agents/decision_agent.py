import logging
from typing import Dict, Any
from src.agents.base_agent import BaseAgent
from src.graph_builder.state_schema import WorkflowState

logger = logging.getLogger(__name__)

class DecisionAgent(BaseAgent):
    """
    Agent responsible for making decisions based on conditions defined in its configuration.
    It evaluates conditions against the current workflow state and updates the state
    with the decision result, which can then be used for conditional routing in the graph.
    """
    async def execute(self, state: WorkflowState) -> Dict[str, Any]:
        """
        1. Evaluate condition from config
        2. Update state with decision result
        3. Return updated state
        
        Used for: checking email counts, response status, analysis results, etc.
        """
        logger.info(f"DecisionAgent executing for workflow_id: {state['workflow_id']}, entity_id: {state['entity_id']}")
        updated_state = state.copy()
        decision_config = self.config.get("decision_config", {})
        
        condition_expression = decision_config.get("condition")
        if not condition_expression:
            error_msg = "No 'condition' defined in config for DecisionAgent."
            logger.error(error_msg)
            updated_state["errors"].append(error_msg)
            updated_state["status"] = "failed"
            return dict(updated_state)

        decision_result = False
        try:
            # Evaluate the condition. This is a simplified approach.
            # For production, consider a safer expression evaluator (e.g., using asteval or a custom parser)
            # to prevent arbitrary code execution.
            # For now, we'll assume simple string comparisons or numeric checks on state.data.
            # Example condition_expression: "state.data.analysis.interest_level > 0.7"
            # Or "state.data.email_count == 0"
            
            # A very basic and UNSAFE eval for demonstration. DO NOT USE IN PRODUCTION.
            # A safer approach would involve parsing the expression into an AST and evaluating it against a restricted context.
            # For this exercise, we'll simulate a decision based on a predefined key.
            
            # Let's assume the condition_expression is a string that directly represents the outcome
            # expected by the EdgeFactory (e.g., "positive_response", "negative_response").
            # The DecisionAgent's role is to determine which of these outcomes is true.
            # For example, if analysis_agent sets state["data"]["analysis"]["interest_level"]
            
            # Example: "positive_response" if state.data.analysis.interest_level > 0.7
            # Example: "negative_response" if state.data.analysis.sentiment == "negative"

            # For a more dynamic condition evaluation, we would need a mini-interpreter.
            # For now, let's assume the 'condition' in decision_config is a simple string
            # that we want to set as 'decision_result' if some internal logic is met.
            # Or, more practically, the 'condition' in the workflow JSON (for edges)
            # is what the decision agent *produces* as its output.

            # Let's refine: The decision agent's config should define *how* to make a decision,
            # and the output of `execute` should be a state update that includes a `decision_result`
            # which the EdgeFactory can then use.

            # Example: decision_config = {"evaluate": "state.data.analysis.interest_level", "operator": ">", "value": 0.7, "on_true": "positive_response", "on_false": "negative_response"}
            
            evaluate_field = decision_config.get("evaluate")
            operator = decision_config.get("operator")
            value = decision_config.get("value")
            on_true = decision_config.get("on_true")
            on_false = decision_config.get("on_false")

            if evaluate_field and operator and value:
                # Safely get the value from state using a simple path parser
                current_value = updated_state.get("data", {})
                for part in evaluate_field.split('.'):
                    if isinstance(current_value, dict):
                        current_value = current_value.get(part)
                    else:
                        current_value = None
                        break
                
                if current_value is not None:
                    if operator == ">":
                        decision_result = current_value > value
                    elif operator == "<":
                        decision_result = current_value < value
                    elif operator == "==":
                        decision_result = current_value == value
                    elif operator == "!=":
                        decision_result = current_value != value
                    # Add more operators as needed
                    else:
                        logger.warning(f"Unsupported operator '{operator}' in DecisionAgent config.")
                else:
                    logger.warning(f"Field '{evaluate_field}' not found or is None in state for DecisionAgent.")
            else:
                logger.warning("DecisionAgent config missing 'evaluate', 'operator', or 'value'. Defaulting to false.")

            final_decision = on_true if decision_result else on_false
            if final_decision:
                updated_state["data"]["decision_result"] = final_decision
                logger.info(f"DecisionAgent made decision: {final_decision} based on condition '{condition_expression}'.")
            else:
                updated_state["data"]["decision_result"] = "no_decision"
                logger.info(f"DecisionAgent could not make a clear decision based on condition '{condition_expression}'.")

            updated_state["status"] = "running" # Still running, just this step completed

        except Exception as e:
            logger.error(f"Error evaluating decision for workflow '{state['workflow_id']}': {e}")
            updated_state["errors"].append(f"DecisionAgent: Decision evaluation failed: {str(e)}")
            updated_state["status"] = "failed"
        
        return dict(updated_state)
