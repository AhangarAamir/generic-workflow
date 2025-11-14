import uvicorn
import asyncio
import logging
from src.core.config import settings
from src.core.database import initialize_db

# Configure logging
logging.basicConfig(level=settings.LOG_LEVEL, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def start_polling_agents():
    logger.info("Starting polling agents...")
    # TODO: Implement actual polling agent startup logic
    # Example: await crm_polling_agent.start()

async def start_api():
    logger.info("Starting FastAPI application...")
    config = uvicorn.Config("src.api.main:app", host="0.0.0.0", port=8000, log_level=settings.LOG_LEVEL.lower())
    server = uvicorn.Server(config)
    await server.serve()

async def main(start_polling: bool, start_api_server: bool):
    logger.info("Initializing database...")
    initialize_db()
    logger.info("Database initialized.")

    tasks = []
    if start_polling:
        tasks.append(start_polling_agents())
    if start_api_server:
        tasks.append(start_api())
    
    if tasks:
        await asyncio.gather(*tasks)
    else:
        logger.info("No services to start. Exiting.")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Multi-Agent Workflow Framework")
    parser.add_argument("--start-polling-agents", action="store_true", help="Start polling agents in the background")
    parser.add_argument("--start-api", action="store_true", help="Start FastAPI server")
    args = parser.parse_args()

    asyncio.run(main(args.start_polling_agents, args.start_api))
