import json
import logging
from typing import Dict, Any
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage
from src.workflow_generation.prompt_builder import WorkflowPromptBuilder
from src.utils.retry import retry_async
from src.core.config import settings

logger = logging.getLogger(__name__)

class WorkflowGenerator:
    def __init__(self, anthropic_client: ChatAnthropic = None, prompt_builder: WorkflowPromptBuilder = None):
        self.client = anthropic_client or ChatAnthropic(model="claude-sonnet-3.5-20240620", api_key=settings.ANTHROPIC_API_KEY)
        self.prompt_builder = prompt_builder or WorkflowPromptBuilder()

    @retry_async(tries=3, delay=2, backoff=2, logger=logger)
    async def generate_workflow(self, user_prompt: str) -> Dict[str, Any]:
        """
        1. Build prompt using PromptBuilder
        2. Call Claude API with tools metadata and examples
        3. Parse LLM response to extract JSON
        4. Retry if validation fails (max 3 attempts)
        5. Return validated workflow JSON
        """
        full_prompt_data = self.prompt_builder.build_prompt(user_prompt)

        system_message_content = full_prompt_data["system"]
        user_message_content = (
            f"User Requirements: {full_prompt_data['user_requirements']}\n\n"
            f"Available Tools: {json.dumps(full_prompt_data['available_tools'], indent=2)}\n\n"
            f"Example Workflows: {json.dumps(full_prompt_data['example_workflows'], indent=2)}\n\n"
            f"Workflow JSON Schema: {json.dumps(full_prompt_data['workflow_json_schema'], indent=2)}\n\n"
            "Please generate a workflow in JSON format that strictly adheres to the provided schema and fulfills the user requirements. "
            "Only output the JSON, no conversational text."
        )

        messages = [
            SystemMessage(content=system_message_content),
            HumanMessage(content=user_message_content)
        ]

        logger.info("Calling LLM to generate workflow...")
        response = await self.client.ainvoke(messages)
        
        # Ensure content is a string, as it can sometimes be a list of content blocks
        generated_content = ""
        if isinstance(response.content, str):
            generated_content = response.content
        elif isinstance(response.content, list):
            # Assuming the primary content is the first string item or a dict that can be stringified
            for item in response.content:
                if isinstance(item, str):
                    generated_content = item
                    break
                elif isinstance(item, dict) and 'text' in item: # For cases like Anthropic's tool_use blocks
                    generated_content = item['text']
                    break
            if not generated_content and response.content: # Fallback if no string/text found
                generated_content = str(response.content[0]) # Take the first item as a string

        logger.debug(f"LLM Raw Response: {generated_content}")

        try:
            # Attempt to extract JSON. Claude often wraps JSON in markdown code blocks.
            json_string = generated_content.strip()
            if json_string.startswith("```json") and json_string.endswith("```"):
                json_string = json_string[7:-3].strip()
            
            workflow_json = json.loads(json_string)
            logger.info("Successfully generated workflow JSON from LLM.")
            return workflow_json
        except json.JSONDecodeError as e:
            logger.error(f"Failed to decode JSON from LLM response: {e}")
            logger.error(f"Problematic content: {generated_content}")
            raise ValueError("LLM did not return valid JSON.") from e
