import json
from typing import List, Dict, Any

class WorkflowPromptBuilder:
    def __init__(self, tools_metadata_path: str = "config/tools_metadata.json",
                 example_workflows_path: str = "config/example_workflows.json",
                 prompt_templates_path: str = "config/prompt_templates.json"):
        self.tools_metadata = self._load_json(tools_metadata_path)
        self.example_workflows = self._load_json(example_workflows_path)
        self.prompt_templates = self._load_json(prompt_templates_path)

    def _load_json(self, path: str) -> Dict[str, Any]:
        with open(path, 'r') as f:
            return json.load(f)

    def build_prompt(self, user_prompt: str) -> Dict[str, Any]:
        """
        Build complete prompt for LLM including:
        1. System prompt
        2. Available tools metadata
        3. Example workflows
        4. User requirements
        5. JSON schema definition
        
        Returns structured prompt for Claude
        """
        system_prompt = self.prompt_templates.get("system_prompt", "You are a helpful AI assistant.")
        workflow_json_schema = self.prompt_templates.get("workflow_json_schema", {})

        # Combine all information into a structured prompt for the LLM
        full_prompt = {
            "system": system_prompt,
            "user_requirements": user_prompt,
            "available_tools": self.tools_metadata,
            "example_workflows": self.example_workflows,
            "workflow_json_schema": workflow_json_schema
        }
        return full_prompt
