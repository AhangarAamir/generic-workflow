import datetime
from peewee import (
    Model,
    PostgresqlDatabase,
    CharField,
    TextField,
    DateTimeField,
    ForeignKeyField,
    JSONField,
    IntegerField,
    AutoField,
)
from src.core.config import settings

# Initialize the database connection
# This will be connected/closed in the application's lifespan (e.g., FastAPI startup/shutdown)
db = PostgresqlDatabase(settings.DATABASE_URL)

class BaseModel(Model):
    class Meta:
        database = db

class Workflow(BaseModel):
    id = AutoField()
    name = CharField()
    json_definition = JSONField()
    type = CharField()  # e.g., 'crm_lead', 'support_ticket'
    created_at = DateTimeField(default=datetime.datetime.now)
    status = CharField(default="inactive")  # e.g., 'active', 'inactive', 'archived'

class WorkflowExecution(BaseModel):
    id = AutoField()
    workflow = ForeignKeyField(Workflow, backref="executions")
    entity_id = CharField()  # The ID of the entity that triggered the workflow (e.g., lead_id)
    status = CharField(default="running")  # e.g., 'running', 'completed', 'failed', 'paused'
    state = JSONField(null=True)  # The current state of the LangGraph
    created_at = DateTimeField(default=datetime.datetime.now)
    completed_at = DateTimeField(null=True)

class WorkflowCheckpoint(BaseModel):
    id = AutoField()
    execution = ForeignKeyField(WorkflowExecution, backref="checkpoints")
    node_id = CharField()
    state = JSONField()
    timestamp = DateTimeField(default=datetime.datetime.now)

class Lead(BaseModel):
    """A simple model for leads, as an example."""
    id = AutoField()
    name = CharField()
    email = CharField(unique=True)
    status = CharField(default="new")
    score = IntegerField(default=0)
    metadata = JSONField(null=True)

# Utility function to create tables
def create_tables():
    """Creates the database tables if they don't already exist."""
    with db:
        db.create_tables([Workflow, WorkflowExecution, WorkflowCheckpoint, Lead])

if __name__ == "__main__":
    # This allows you to create the tables by running this file directly
    print("Creating database tables...")
    create_tables()
    print("Tables created successfully.")