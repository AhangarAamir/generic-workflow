import asyncio
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

class BasePollingAgent:
    """
    Base class for all polling agents.
    Provides a basic polling loop and lifecycle management.
    """
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.interval = config.get("polling_interval", 300) # Default to 5 minutes
        self.running = False
        self.agent_type = self.__class__.__name__ # e.g., "CRMPollingAgent"

    async def start(self):
        """Starts the polling loop."""
        if self.running:
            logger.warning(f"{self.agent_type} is already running.")
            return

        self.running = True
        logger.info(f"Starting {self.agent_type} with polling interval: {self.interval} seconds.")
        while self.running:
            try:
                await self.poll()
            except Exception as e:
                logger.error(f"Error during {self.agent_type} polling: {e}", exc_info=True)
            await asyncio.sleep(self.interval)
        logger.info(f"{self.agent_type} stopped.")

    async def poll(self):
        """
        Abstract method to be overridden by subclasses.
        Contains the core logic for polling a data source.
        """
        raise NotImplementedError("Subclasses must implement the 'poll' method.")

    def stop(self):
        """Stops the polling loop."""
        logger.info(f"Stopping {self.agent_type}.")
        self.running = False
