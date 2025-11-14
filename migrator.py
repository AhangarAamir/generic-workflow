from peewee_migrate import Router
from src.core.database import db, initialize_database, close_database
import logging
import argparse

# Configure logging for the migrator
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def run_migrations(router):
    """Apply all pending migrations."""
    logger.info("Running database migrations...")
    router.run()
    logger.info("Migrations completed.")

def create_migration(router, name: str):
    """Create a new migration file."""
    logger.info(f"Creating migration: {name}")
    router.create(name)
    logger.info("Migration file created.")

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Database Migration Manager")
    parser.add_argument('command', choices=['migrate', 'create'], help="Command to execute")
    parser.add_argument('--name', '-n', help="Name of the migration to create")

    args = parser.parse_args()

    initialize_database()
    router = Router(db, migrate_dir='migrations', logger=logger)

    try:
        if args.command == 'migrate':
            run_migrations(router)
        elif args.command == 'create':
            if not args.name:
                print("Error: The --name argument is required for the 'create' command.")
            else:
                create_migration(router, args.name)
    finally:
        close_database()