from datetime import datetime
from peewee import *
from playhouse.postgres_ext import PostgresqlExtDatabase, JSONField
from urllib.parse import urlparse
from src.core.config import settings

# Parse the DATABASE_URL
db_url = urlparse(str(settings.DATABASE_URL))

db = PostgresqlExtDatabase(
    database=db_url.path[1:],
    user=db_url.username,
    password=db_url.password,
    host=db_url.hostname,
    port=db_url.port
)

class BaseModel(Model):
    class Meta:
        database = db

class Workflow(BaseModel):
    id = UUIDField(primary_key=True)
    name = CharField(unique=True)
    json_definition = JSONField()
    type = CharField()
    created_at = DateTimeField(default=datetime.now)
    status = CharField(default="draft") # draft, active, inactive

class WorkflowExecution(BaseModel):
    id = UUIDField(primary_key=True)
    workflow = ForeignKeyField(Workflow, backref='executions')
    entity_id = CharField(index=True) # e.g., lead_id, ticket_id
    status = CharField(default="pending") # pending, running, completed, failed, retrying
    state = JSONField() # Current state of the LangGraph
    created_at = DateTimeField(default=datetime.now)
    completed_at = DateTimeField(null=True)

class WorkflowCheckpoint(BaseModel):
    id = UUIDField(primary_key=True)
    execution = ForeignKeyField(WorkflowExecution, backref='checkpoints')
    node_id = CharField()
    state = JSONField()
    timestamp = DateTimeField(default=datetime.now)

class Lead(BaseModel):
    id = UUIDField(primary_key=True)
    name = CharField()
    email = CharField(unique=True)
    status = CharField(default="new") # new, contacted, qualified, unqualified, converted
    score = IntegerField(default=0)
    metadata = JSONField(default=dict) # Store additional CRM-specific data

def initialize_db():
    db.connect()
    db.create_tables([Workflow, WorkflowExecution, WorkflowCheckpoint, Lead])
    db.close()
