import logging
from typing import Dict, Any, Optional, List
from datetime import datetime # Import datetime
from pydantic import BaseModel, Field
from requests_oauthlib import OAuth2Session
from src.core.config import settings
from src.tools.base_tool import BaseCustomTool

logger = logging.getLogger(__name__)

# --- Pydantic Models for Tool Arguments ---
class GetLeadArgs(BaseModel):
    lead_id: str = Field(..., description="The ID of the lead to fetch.")

class UpdateLeadArgs(BaseModel):
    lead_id: str = Field(..., description="The ID of the lead to update.")
    fields: Dict[str, Any] = Field(..., description="A dictionary of fields to update on the lead.")

class CreateTaskArgs(BaseModel):
    lead_id: str = Field(..., description="The ID of the lead to associate the task with.")
    task_data: Dict[str, Any] = Field(..., description="A dictionary containing task details (e.g., subject, description, priority).")

class LogActivityArgs(BaseModel):
    lead_id: str = Field(..., description="The ID of the lead to log activity for.")
    activity: Dict[str, Any] = Field(..., description="A dictionary containing activity details (e.g., type, description, timestamp).")

# --- CRM Client Base and Implementations ---
class BaseCRMClient:
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.access_token: Optional[str] = None
        self.refresh_token: Optional[str] = None
        self.token_expires_at: Optional[float] = None # Unix timestamp

    async def refresh_oauth_token(self):
        """Refreshes the OAuth2 token."""
        raise NotImplementedError

    async def get_lead(self, lead_id: str) -> Dict[str, Any]:
        raise NotImplementedError

    async def update_lead(self, lead_id: str, fields: Dict[str, Any]):
        raise NotImplementedError

    async def create_task(self, lead_id: str, task_data: Dict[str, Any]):
        raise NotImplementedError

    async def log_activity(self, lead_id: str, activity: Dict[str, Any]):
        raise NotImplementedError

class ZohoCRMClient(BaseCRMClient):
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.client_id = settings.ZOHO_CLIENT_ID
        self.client_secret = settings.ZOHO_CLIENT_SECRET
        self.redirect_uri = settings.ZOHO_REDIRECT_URI
        self.auth_url = "https://accounts.zoho.com/oauth/v2/auth"
        self.token_url = "https://accounts.zoho.com/oauth/v2/token"
        self.api_base_url = "https://www.zohoapis.com/crm/v4/" # Or v3 depending on API version

    async def refresh_oauth_token(self):
        logger.info("Simulating Zoho OAuth token refresh.")
        # In a real implementation, use self.refresh_token to get a new access_token
        # and update self.access_token, self.refresh_token, self.token_expires_at
        self.access_token = "mock_zoho_access_token"
        self.token_expires_at = datetime.now().timestamp() + 3600 # 1 hour from now
        logger.info("Zoho token refreshed (simulated).")

    async def get_lead(self, lead_id: str) -> Dict[str, Any]:
        logger.info(f"Simulating Zoho get_lead for ID: {lead_id}")
        return {"id": lead_id, "name": "Simulated Zoho Lead", "email": "zoho@example.com", "status": "New"}

    async def update_lead(self, lead_id: str, fields: Dict[str, Any]):
        logger.info(f"Simulating Zoho update_lead for ID: {lead_id} with fields: {fields}")
        return {"status": "success", "lead_id": lead_id, "updated_fields": fields}

    async def create_task(self, lead_id: str, task_data: Dict[str, Any]):
        logger.info(f"Simulating Zoho create_task for ID: {lead_id} with data: {task_data}")
        return {"status": "success", "task_id": "zoho_task_123"}

    async def log_activity(self, lead_id: str, activity: Dict[str, Any]):
        logger.info(f"Simulating Zoho log_activity for ID: {lead_id} with activity: {activity}")
        return {"status": "success", "activity_id": "zoho_activity_456"}

class HubSpotCRMClient(BaseCRMClient):
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.client_id = settings.HUBSPOT_CLIENT_ID
        self.client_secret = settings.HUBSPOT_CLIENT_SECRET
        self.redirect_uri = settings.HUBSPOT_REDIRECT_URI
        self.auth_url = "https://app.hubspot.com/oauth/authorize"
        self.token_url = "https://api.hubapi.com/oauth/v1/token"
        self.api_base_url = "https://api.hubapi.com/"

    async def refresh_oauth_token(self):
        logger.info("Simulating HubSpot OAuth token refresh.")
        self.access_token = "mock_hubspot_access_token"
        self.token_expires_at = datetime.now().timestamp() + 3600
        logger.info("HubSpot token refreshed (simulated).")

    async def get_lead(self, lead_id: str) -> Dict[str, Any]:
        logger.info(f"Simulating HubSpot get_lead for ID: {lead_id}")
        return {"id": lead_id, "name": "Simulated HubSpot Lead", "email": "hubspot@example.com", "lifecyclestage": "lead"}

    async def update_lead(self, lead_id: str, fields: Dict[str, Any]):
        logger.info(f"Simulating HubSpot update_lead for ID: {lead_id} with fields: {fields}")
        return {"status": "success", "lead_id": lead_id, "updated_fields": fields}

    async def create_task(self, lead_id: str, task_data: Dict[str, Any]):
        logger.info(f"Simulating HubSpot create_task for ID: {lead_id} with data: {task_data}")
        return {"status": "success", "task_id": "hubspot_task_123"}

    async def log_activity(self, lead_id: str, activity: Dict[str, Any]):
        logger.info(f"Simulating HubSpot log_activity for ID: {lead_id} with activity: {activity}")
        return {"status": "success", "activity_id": "hubspot_activity_456"}

class SalesforceCRMClient(BaseCRMClient):
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.client_id = settings.SALESFORCE_CLIENT_ID
        self.client_secret = settings.SALESFORCE_CLIENT_SECRET
        self.redirect_uri = settings.SALESFORCE_REDIRECT_URI
        self.login_url = settings.SALESFORCE_LOGIN_URL
        self.auth_url = f"{self.login_url}/services/oauth2/authorize"
        self.token_url = f"{self.login_url}/services/oauth2/token"
        self.api_base_url: Optional[str] = None # Instance URL from token response

    async def refresh_oauth_token(self):
        logger.info("Simulating Salesforce OAuth token refresh.")
        self.access_token = "mock_salesforce_access_token"
        self.api_base_url = "https://mock.salesforce.com/services/data/v58.0/" # Example instance URL
        self.token_expires_at = datetime.now().timestamp() + 3600
        logger.info("Salesforce token refreshed (simulated).")

    async def get_lead(self, lead_id: str) -> Dict[str, Any]:
        logger.info(f"Simulating Salesforce get_lead for ID: {lead_id}")
        return {"Id": lead_id, "Name": "Simulated Salesforce Lead", "Email": "salesforce@example.com", "Status": "New"}

    async def update_lead(self, lead_id: str, fields: Dict[str, Any]):
        logger.info(f"Simulating Salesforce update_lead for ID: {lead_id} with fields: {fields}")
        return {"status": "success", "Id": lead_id, "updated_fields": fields}

    async def create_task(self, lead_id: str, task_data: Dict[str, Any]):
        logger.info(f"Simulating Salesforce create_task for ID: {lead_id} with data: {task_data}")
        return {"status": "success", "Id": "salesforce_task_123"}

    async def log_activity(self, lead_id: str, activity: Dict[str, Any]):
        logger.info(f"Simulating Salesforce log_activity for ID: {lead_id} with activity: {activity}")
        return {"status": "success", "Id": "salesforce_activity_456"}

# --- Main CRM Tool ---
class CRMTool(BaseCustomTool):
    """
    Tool for interacting with various CRM systems (Zoho, HubSpot, Salesforce).
    Dispatches calls to the appropriate CRM client based on configuration.
    """
    name: str = "crm_tool"
    description: str = "Interact with CRM system (get lead, update lead, create task, log activity)."
    
    def __init__(self, tool_config: Dict[str, Any]):
        super().__init__(tool_config)
        self.crm_clients: Dict[str, BaseCRMClient] = {}
        self._initialize_crm_clients()

    def _initialize_crm_clients(self):
        """Initializes CRM clients based on available configurations."""
        if settings.ZOHO_CLIENT_ID and settings.ZOHO_CLIENT_SECRET:
            self.crm_clients["zoho"] = ZohoCRMClient(self.config)
            logger.info("Zoho CRM client initialized.")
        if settings.HUBSPOT_CLIENT_ID and settings.HUBSPOT_CLIENT_SECRET:
            self.crm_clients["hubspot"] = HubSpotCRMClient(self.config)
            logger.info("HubSpot CRM client initialized.")
        if settings.SALESFORCE_CLIENT_ID and settings.SALESFORCE_CLIENT_SECRET:
            self.crm_clients["salesforce"] = SalesforceCRMClient(self.config)
            logger.info("Salesforce CRM client initialized.")
        
        if not self.crm_clients:
            logger.warning("No CRM clients initialized. Check .env configuration for CRM credentials.")

    def _get_active_crm_client(self) -> BaseCRMClient:
        """
        Determines the active CRM client based on tool_config or defaults.
        For simplicity, if 'crm_type' is in config, use that. Otherwise, pick the first available.
        """
        crm_type = self.config.get("crm_type")
        if crm_type and crm_type in self.crm_clients:
            return self.crm_clients[crm_type]
        
        if self.crm_clients:
            # Default to the first available CRM if not specified
            default_crm = list(self.crm_clients.keys())[0]
            logger.warning(f"CRM type not specified in tool config, defaulting to '{default_crm}'.")
            return self.crm_clients[default_crm]
        
        raise ValueError("No active CRM client available. Please configure CRM credentials in .env.")

    async def get_lead(self, lead_id: str) -> Dict[str, Any]:
        client = self._get_active_crm_client()
        return await client.get_lead(lead_id)

    async def update_lead(self, lead_id: str, fields: Dict[str, Any]):
        client = self._get_active_crm_client()
        return await client.update_lead(lead_id, fields)

    async def create_task(self, lead_id: str, task_data: Dict[str, Any]):
        client = self._get_active_crm_client()
        return await client.create_task(lead_id, task_data)

    async def log_activity(self, lead_id: str, activity: Dict[str, Any]):
        client = self._get_active_crm_client()
        return await client.log_activity(lead_id, activity)
