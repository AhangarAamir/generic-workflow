import logging
import json # Import json module
from typing import Dict, Any
from langchain_core.prompts import ChatPromptTemplate
from src.agents.base_agent import BaseAgent
from src.graph_builder.state_schema import WorkflowState

logger = logging.getLogger(__name__)

class AnalysisAgent(BaseAgent):
    """
    Agent responsible for analyzing response content using an LLM.
    It updates the workflow state with analysis results like interest level, sentiment, etc.
    """
    async def execute(self, state: WorkflowState) -> Dict[str, Any]:
        """
        1. Get response_content from state
        2. Build analysis prompt from config
        3. Call LLM to analyze response
        4. Parse LLM response (interest_level, sentiment, etc.)
        5. Update state with analysis results
        6. Return updated state
        """
        logger.info(f"AnalysisAgent executing for workflow_id: {state['workflow_id']}, entity_id: {state['entity_id']}")
        updated_state = state.copy()
        analysis_config = self.config.get("analysis_config", {})
        
        response_content = state.get("data", {}).get("response_content")
        if not response_content:
            error_msg = "No 'response_content' found in state for AnalysisAgent."
            logger.warning(error_msg)
            updated_state["errors"].append(error_msg)
            updated_state["status"] = "failed"
            return dict(updated_state)

        analysis_prompt_template = analysis_config.get("prompt_template", 
            "Analyze the following text for sentiment (positive, neutral, negative) and interest level (0.0 to 1.0, where 1.0 is very interested). "
            "Provide the output as a JSON object with 'sentiment' and 'interest_level' keys. Text: {text}"
        )
        
        formatted_prompt = analysis_prompt_template.format(text=response_content)

        messages = [
            ("system", "You are an AI assistant that analyzes text and extracts sentiment and interest level in JSON format."),
            ("human", formatted_prompt)
        ]

        try:
            llm_response = await self.llm.ainvoke(messages)
            
            # Ensure content is a string, as it can sometimes be a list of content blocks
            generated_content = ""
            if isinstance(llm_response.content, str):
                generated_content = llm_response.content
            elif isinstance(llm_response.content, list):
                for item in llm_response.content:
                    if isinstance(item, str):
                        generated_content = item
                        break
                    elif isinstance(item, dict) and 'text' in item:
                        generated_content = item['text']
                        break
                if not generated_content and llm_response.content:
                    generated_content = str(llm_response.content[0])

            logger.debug(f"LLM Analysis Raw Response: {generated_content}")

            # Attempt to extract JSON. Claude often wraps JSON in markdown code blocks.
            json_string = generated_content.strip()
            if json_string.startswith("```json") and json_string.endswith("```"):
                json_string = json_string[7:-3].strip()
            
            analysis_results = json.loads(json_string)
            
            # Validate expected keys
            if "sentiment" not in analysis_results or "interest_level" not in analysis_results:
                raise ValueError("LLM response missing 'sentiment' or 'interest_level' keys.")

            updated_state["data"]["analysis"] = analysis_results
            updated_state["status"] = "running" # Still running, just this step completed
            logger.info(f"AnalysisAgent successfully analyzed response. Results: {analysis_results}")

        except Exception as e:
            logger.error(f"Failed to analyze response with LLM: {e}")
            updated_state["errors"].append(f"AnalysisAgent: Failed to analyze response: {str(e)}")
            updated_state["status"] = "failed"
        
        return dict(updated_state)
