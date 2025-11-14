import logging
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail
from src.core.config import settings
from src.tools.base_tool import BaseCustomTool

logger = logging.getLogger(__name__)

class SendEmailArgs(BaseModel):
    to: str = Field(..., description="The recipient's email address.")
    subject: str = Field(..., description="The subject of the email.")
    body: str = Field(..., description="The plain text or HTML body of the email.")
    attachments: Optional[List[Dict[str, Any]]] = Field(None, description="List of attachments, each as a dict with 'filename', 'content', 'type'.")

class EmailTool(BaseCustomTool):
    """
    Tool for sending and receiving emails using SendGrid.
    """
    name: str = "email_tool"
    description: str = "Send and receive emails, check inbox."

    def __init__(self, tool_config: Dict[str, Any]):
        super().__init__(tool_config)
        self.sendgrid_client = SendGridAPIClient(settings.SENDGRID_API_KEY)
        # For receiving emails, a more complex setup (e.g., polling an inbox, webhooks) would be needed.
        # This implementation focuses on sending.

    async def send_email(self, to: str, subject: str, body: str, attachments: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
        """
        Send an email using the SendGrid API.
        """
        message = Mail(
            from_email=self.config.get("from_email", "noreply@example.com"), # Configurable sender email
            to_emails=to,
            subject=subject,
            html_content=body # Assuming body can be HTML
        )

        if attachments:
            for attachment in attachments:
                # Example attachment structure: {'filename': 'report.pdf', 'content': 'base64_encoded_content', 'type': 'application/pdf'}
                message.add_attachment(attachment)

        try:
            response = self.sendgrid_client.send(message)
            logger.info(f"Email sent successfully to {to}. Status Code: {response.status_code}")
            return {"status": "success", "status_code": response.status_code, "headers": dict(response.headers)}
        except Exception as e:
            logger.error(f"Failed to send email to {to}: {e}")
            raise

    async def check_inbox(self, email: str, since_date: str) -> Dict[str, Any]:
        """
        Check for responses in an inbox since a specific date.
        Note: This is a placeholder. Real email reception requires more complex setup.
        """
        logger.warning(f"EmailTool.check_inbox is a placeholder and does not actively check an inbox. Simulating no new emails for {email} since {since_date}.")
        return {"status": "simulated_success", "new_emails": []}

    async def read_email(self, email_id: str) -> Dict[str, Any]:
        """
        Read a specific email by ID.
        Note: This is a placeholder. Real email reception requires more complex setup.
        """
        logger.warning(f"EmailTool.read_email is a placeholder and does not actively read emails. Simulating email content for ID {email_id}.")
        return {"status": "simulated_success", "email_id": email_id, "subject": "Simulated Email", "body": "This is a simulated email body."}
