from src.agents.base_agent import BaseAgent
from src.tools.calendar_tool import CalendarTool

class DemoAgent(BaseAgent):
    async def execute(self, state: dict) -> dict:
        """
        Schedules a demo using the calendar tool.
        """
        print("Executing Demo Agent...")

        calendar_tool = next((t for t in self.tools if isinstance(t, CalendarTool)), None)
        if not calendar_tool:
            raise ValueError("CalendarTool not found in the agent's tools.")

        # Details for the demo would be in the state, coming from a lead or analysis
        lead_name = state.get("lead_name", "Valued Lead")
        lead_email = state.get("lead_email")
        
        if not lead_email:
            raise ValueError("lead_email not found in state for DemoAgent.")

        # In a real workflow, the agent might first check for availability
        # For simplicity, we'll just create a placeholder event.
        event_details = {
            "title": f"Demo with {lead_name}",
            "start_time": "2025-12-02T10:00:00Z", # This would be dynamically determined
            "end_time": "2025-12-02T10:30:00Z",
            "attendees": [lead_email, "sales.rep@example.com"]
        }

        result = await calendar_tool.create_event(**event_details)

        state["demo_scheduled"] = True
        state["demo_event_id"] = result.get("event_id")
        state["demo_scheduled_timestamp"] = "a_timestamp"

        print(f"Demo Agent finished. Demo scheduled with event ID: {result.get('event_id')}")
        return state
