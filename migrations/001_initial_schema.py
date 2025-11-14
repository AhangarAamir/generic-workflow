"""Peewee migration: initial_schema

Some description of the migration.
"""

import peewee as pw
from peewee_migrate import Migrator
from playhouse.postgres_ext import JSONField
import datetime

def migrate(migrator: Migrator, database: pw.Database, fake=False, **kwargs):
    """Write your migrations here."""
    
    @migrator.create_model
    class Workflow(pw.Model):
        id = pw.AutoField()
        name = pw.CharField(max_length=255)
        json_definition = JSONField()
        type = pw.CharField(max_length=255)
        created_at = pw.DateTimeField(default=datetime.datetime.now)
        status = pw.CharField(max_length=255, default='inactive')

        class Meta:
            table_name = "workflow"

    @migrator.create_model
    class WorkflowExecution(pw.Model):
        id = pw.AutoField()
        workflow = pw.ForeignKeyField(column_name='workflow_id', field='id', model=migrator.orm['workflow'])
        entity_id = pw.CharField(max_length=255)
        status = pw.CharField(max_length=255)
        state = JSONField(null=True)
        created_at = pw.DateTimeField(default=datetime.datetime.now)
        completed_at = pw.DateTimeField(null=True)

        class Meta:
            table_name = "workflowexecution"

    @migrator.create_model
    class WorkflowCheckpoint(pw.Model):
        id = pw.AutoField()
        execution = pw.ForeignKeyField(column_name='execution_id', field='id', model=migrator.orm['workflowexecution'])
        node_id = pw.CharField(max_length=255)
        state = JSONField()
        timestamp = pw.DateTimeField(default=datetime.datetime.now)

        class Meta:
            table_name = "workflowcheckpoint"

    @migrator.create_model
    class Lead(pw.Model):
        id = pw.AutoField()
        name = pw.CharField(max_length=255)
        email = pw.CharField(max_length=255, unique=True)
        status = pw.CharField(max_length=255)
        score = pw.IntegerField(default=0)
        metadata = JSONField(null=True)

        class Meta:
            table_name = "lead"


def rollback(migrator: Migrator, database: pw.Database, fake=False, **kwargs):
    """Write your rollback migrations here."""
    migrator.remove_model('lead')
    migrator.remove_model('workflowcheckpoint')
    migrator.remove_model('workflowexecution')
    migrator.remove_model('workflow')