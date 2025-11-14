import logging
from typing import Dict, Any, Optional
from datetime import datetime
from langchain_core.prompts import ChatPromptTemplate
from src.agents.base_agent import BaseAgent
from src.graph_builder.state_schema import WorkflowState
from src.tools.email_tool import EmailTool

logger = logging.getLogger(__name__)

class EmailAgent(BaseAgent):
    """
    Agent responsible for generating and sending emails.
    It can use an LLM to generate email bodies based on templates and state variables.
    """
    async def execute(self, state: WorkflowState) -> Dict[str, Any]:
        """
        1. Get email template or generate using LLM
        2. If prompt_template in config:
           - Format prompt with state variables
           - Call LLM to generate email body
           - Store generated body in state
        3. Call email_tool to send email
        4. Update state with email_sent, timestamp
        5. Return updated state
        """
        logger.info(f"EmailAgent executing for workflow_id: {state['workflow_id']}, entity_id: {state['entity_id']}")
        updated_state = state.copy()
        email_config = self.config.get("email_config", {})
        prompt_template_name = email_config.get("prompt_template")
        
        email_body = ""
        if prompt_template_name:
            # Assuming prompt_templates are loaded elsewhere or passed in
            # For now, let's use a simple placeholder or direct LLM call
            # In a real scenario, we'd fetch the template from config/prompt_templates.json
            # and format it with state.data
            
            # Example: Simple LLM call to generate email body
            template = f"Generate a professional email for a lead based on the following context: {state.get('data', {})}. The email should be for a {prompt_template_name} scenario."
            
            messages = [
                ("system", "You are an AI assistant that generates concise and professional email bodies."),
                ("human", template)
            ]
            
            try:
                response = await self.llm.ainvoke(messages)
                
                # Ensure content is a string, as it can sometimes be a list of content blocks
                if isinstance(response.content, str):
                    email_body = response.content
                elif isinstance(response.content, list):
                    for item in response.content:
                        if isinstance(item, str):
                            email_body = item
                            break
                        elif isinstance(item, dict) and 'text' in item:
                            email_body = item['text']
                            break
                    if not email_body and response.content:
                        email_body = str(response.content[0])

                logger.info(f"LLM generated email body for template '{prompt_template_name}'.")
            except Exception as e:
                logger.error(f"Failed to generate email body with LLM: {e}")
                updated_state["errors"].append(f"EmailAgent: Failed to generate email body: {str(e)}")
                updated_state["status"] = "failed"
                return dict(updated_state)
        else:
            # If no prompt template, perhaps a direct body is provided or it's an error
            email_body = email_config.get("body", "Default email body.")
            logger.warning(f"EmailAgent: No prompt_template specified. Using default or provided body.")

        # Assuming email_tool is bound and available
        email_tool_instance: Optional[EmailTool] = None
        for tool in self.tools:
            if isinstance(tool, EmailTool): # Check if it's specifically an EmailTool
                email_tool_instance = tool
                break
        
        if not email_tool_instance:
            error_msg = "EmailTool not bound to EmailAgent."
            logger.error(error_msg)
            updated_state["errors"].append(error_msg)
            updated_state["status"] = "failed"
            return dict(updated_state)

        to_email = state.get("data", {}).get("lead_email") or email_config.get("to")
        subject = email_config.get("subject", "Automated Workflow Email")

        if not to_email:
            error_msg = "Recipient email not found in state or config for EmailAgent."
            logger.error(error_msg)
            updated_state["errors"].append(error_msg)
            updated_state["status"] = "failed"
            return dict(updated_state)

        try:
            # Call the async send_email method of the EmailTool
            await email_tool_instance.send_email(to=to_email, subject=subject, body=email_body)
            logger.info(f"Email sent to {to_email} with subject '{subject}'.")
            updated_state["data"]["email_sent"] = True
            updated_state["data"]["last_email_sent_at"] = datetime.now().isoformat()
            updated_state["data"]["last_email_body"] = email_body
            updated_state["status"] = "running" # Still running, just this step completed
        except Exception as e:
            logger.error(f"Failed to send email using EmailTool: {e}")
            updated_state["errors"].append(f"EmailAgent: Failed to send email: {str(e)}")
            updated_state["status"] = "failed"
        
        return dict(updated_state)
