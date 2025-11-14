# Multi-Agent Workflow Framework - Implementation Instructions

## Project Overview
Build a complete multi-agent workflow automation framework using LangGraph and LangChain that:
1. Takes user prompts and generates workflows using LLM
2. Uses polling agents to monitor data sources (CRM, Marketing, Support)
3. Executes workflows dynamically based on JSON configurations
4. Supports pluggable tools and agents

## Technology Stack
- **Python 3.11+**
- **LangGraph** (for workflow orchestration)
- **LangChain** (for agents and tools)
- **Anthropic Claude Sonnet 4** (LLM)
- **PostgreSQL** (for storing workflows and state)
- **Redis** (for caching and rate limiting)
- **FastAPI** (for REST API)
- **Pydantic** (for data validation)

## Project Structure
```
project_root/
├── src/
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py                    # Configuration management
│   │   └── database.py                  # Database connections
│   ├── workflow_generation/
│   │   ├── __init__.py
│   │   ├── prompt_builder.py            # Builds prompts for LLM
│   │   ├── workflow_generator.py        # Calls LLM to generate workflow
│   │   ├── workflow_validator.py        # Validates generated JSON
│   │   └── workflow_repository.py       # Stores workflows in DB
│   ├── graph_builder/
│   │   ├── __init__.py
│   │   ├── graph_factory.py             # Builds LangGraph from JSON
│   │   ├── node_factory.py              # Creates graph nodes
│   │   ├── edge_factory.py              # Creates graph edges
│   │   └── state_schema.py              # Defines state schemas
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── base_agent.py                # Base agent class
│   │   ├── email_agent.py               # Email generation agent
│   │   ├── crm_agent.py                 # CRM interaction agent
│   │   ├── demo_agent.py                # Demo scheduling agent
│   │   ├── analysis_agent.py            # Response analysis agent
│   │   ├── decision_agent.py            # Decision making agent
│   │   └── agent_registry.py            # Registry for all agents
│   ├── tools/
│   │   ├── __init__.py
│   │   ├── base_tool.py                 # Base tool class
│   │   ├── email_tool.py                # Email sending/receiving
│   │   ├── crm_tool.py                  # CRM API integration
│   │   ├── calendar_tool.py             # Calendar management
│   │   ├── document_tool.py             # Document generation
│   │   └── tool_registry.py             # Registry for all tools
│   ├── polling_agents/
│   │   ├── __init__.py
│   │   ├── base_polling_agent.py        # Base polling agent
│   │   ├── crm_polling_agent.py         # Polls CRM for leads
│   │   ├── marketing_polling_agent.py   # Polls marketing campaigns
│   │   ├── support_polling_agent.py     # Polls support tickets
│   │   └── polling_scheduler.py         # Schedules polling tasks
│   ├── execution/
│   │   ├── __init__.py
│   │   ├── workflow_executor.py         # Executes workflows
│   │   ├── state_manager.py             # Manages workflow state
│   │   ├── checkpoint_store.py          # Stores checkpoints
│   │   └── executor_pool.py             # Manages concurrent execution
│   ├── api/
│   │   ├── __init__.py
│   │   ├── main.py                      # FastAPI app
│   │   ├── routes/
│   │   │   ├── workflow_routes.py       # Workflow CRUD endpoints
│   │   │   ├── execution_routes.py      # Execution endpoints
│   │   │   └── monitoring_routes.py     # Monitoring endpoints
│   │   └── schemas/
│   │       ├── workflow_schemas.py      # API request/response models
│   │       └── execution_schemas.py
│   └── utils/
│       ├── __init__.py
│       ├── logger.py                    # Logging setup
│       ├── retry.py                     # Retry logic
│       └── validators.py                # Common validators
├── config/
│   ├── tools_metadata.json              # Available tools metadata
│   ├── example_workflows.json           # Example workflows for LLM
│   └── prompt_templates.json            # Prompt templates
├── tests/
│   ├── test_workflow_generation.py
│   ├── test_graph_builder.py
│   ├── test_agents.py
│   └── test_execution.py
├── requirements.txt
├── .env.example
├── docker-compose.yml
├── README.md
└── main.py                              # Entry point
```

## Implementation Steps

### Phase 1: Core Setup (Priority: High)

#### 1.1 Setup Project Structure
- Create all folders and files as per structure above
- Setup virtual environment
- Install dependencies

#### 1.2 Configuration Management (`src/core/config.py`)
```python
# Required configuration:
- ANTHROPIC_API_KEY
- DATABASE_URL (PostgreSQL)
- REDIS_URL
- SENDGRID_API_KEY (for email tool)
- CRM_API_KEY (for CRM tool)
- Logging configuration
- Polling intervals for each agent type
```

#### 1.3 Database Setup (`src/core/database.py`)
```python
# Create tables:
- workflows (id, name, json_definition, type, created_at, status)
- workflow_executions (id, workflow_id, entity_id, status, state, created_at, completed_at)
- workflow_checkpoints (id, execution_id, node_id, state, timestamp)
- leads (id, name, email, status, score, metadata)
```

### Phase 2: Workflow Generation (Priority: High)

#### 2.1 Prompt Builder (`src/workflow_generation/prompt_builder.py`)
```python
class WorkflowPromptBuilder:
    def build_prompt(self, user_prompt: str) -> dict:
        """
        Build complete prompt for LLM including:
        1. System prompt
        2. Available tools metadata
        3. Example workflows
        4. User requirements
        5. JSON schema definition
        
        Returns structured prompt for Claude
        """
```

#### 2.2 Workflow Generator (`src/workflow_generation/workflow_generator.py`)
```python
class WorkflowGenerator:
    def __init__(self, anthropic_client):
        self.client = anthropic_client
    
    async def generate_workflow(self, user_prompt: str) -> dict:
        """
        1. Build prompt using PromptBuilder
        2. Call Claude API with tools metadata and examples
        3. Parse LLM response to extract JSON
        4. Retry if validation fails (max 3 attempts)
        5. Return validated workflow JSON
        """
```

#### 2.3 Workflow Validator (`src/workflow_generation/workflow_validator.py`)
```python
class WorkflowValidator:
    def validate(self, workflow_json: dict) -> tuple[bool, list[str]]:
        """
        Validate workflow JSON:
        1. Schema validation (required fields)
        2. Node validation (valid agent types, tools exist)
        3. Edge validation (from/to nodes exist)
        4. Logic validation (no circular dependencies without exit condition)
        5. Tool validation (all tools in config)
        
        Returns (is_valid, list_of_errors)
        """
```

### Phase 3: Graph Builder (Priority: High)

#### 3.1 Graph Factory (`src/graph_builder/graph_factory.py`)
```python
from langgraph.graph import StateGraph

class GraphFactory:
    def build_graph(self, workflow_json: dict, agent_registry, tool_registry) -> StateGraph:
        """
        1. Create StateGraph with state schema from workflow
        2. Use NodeFactory to create nodes from workflow.nodes
        3. Use EdgeFactory to create edges from workflow.edges
        4. Add conditional routing based on conditions
        5. Set entry point and finish points
        6. Compile and return graph
        """
```

#### 3.2 Node Factory (`src/graph_builder/node_factory.py`)
```python
class NodeFactory:
    def create_node(self, node_config: dict, agent_registry, tool_registry):
        """
        Create executable node from config:
        1. Get agent from registry
        2. Bind tools to agent
        3. Create node function that:
           - Executes agent with current state
           - Updates state with results
           - Returns updated state
        4. Return node function
        """
```

#### 3.3 Edge Factory (`src/graph_builder/edge_factory.py`)
```python
class EdgeFactory:
    def create_edge(self, edge_config: dict):
        """
        Create edge based on type:
        - default: Simple edge
        - conditional: Edge with condition function
        
        For conditional edges:
        1. Parse condition (field, operator, value)
        2. Create condition function
        3. Return conditional edge
        """
```

### Phase 4: Agents Implementation (Priority: High)

#### 4.1 Base Agent (`src/agents/base_agent.py`)
```python
from langchain.agents import AgentExecutor
from langchain_anthropic import ChatAnthropic

class BaseAgent:
    def __init__(self, agent_config: dict):
        self.config = agent_config
        self.llm = ChatAnthropic(model="claude-sonnet-4-20250514")
        self.tools = []
    
    def bind_tools(self, tools: list):
        """Bind tools to agent"""
        self.tools = tools
    
    async def execute(self, state: dict) -> dict:
        """Execute agent logic and return updated state"""
        raise NotImplementedError
```

#### 4.2 Email Agent (`src/agents/email_agent.py`)
```python
class EmailAgent(BaseAgent):
    async def execute(self, state: dict) -> dict:
        """
        1. Get email template or generate using LLM
        2. If prompt_template in config:
           - Format prompt with state variables
           - Call LLM to generate email body
           - Store generated body in state
        3. Call email_tool to send email
        4. Update state with email_sent, timestamp
        5. Return updated state
        """
```

#### 4.3 CRM Agent (`src/agents/crm_agent.py`)
```python
class CRMAgent(BaseAgent):
    async def execute(self, state: dict) -> dict:
        """
        1. Get lead_id from state
        2. Build update payload from config.update_fields
        3. Call crm_tool.update_lead()
        4. Log activity if config.log_activity
        5. Update state with crm_updated timestamp
        6. Return updated state
        """
```

#### 4.4 Analysis Agent (`src/agents/analysis_agent.py`)
```python
class AnalysisAgent(BaseAgent):
    async def execute(self, state: dict) -> dict:
        """
        1. Get response_content from state
        2. Build analysis prompt from config
        3. Call LLM to analyze response
        4. Parse LLM response (interest_level, sentiment, etc.)
        5. Update state with analysis results
        6. Return updated state
        """
```

#### 4.5 Decision Agent (`src/agents/decision_agent.py`)
```python
class DecisionAgent(BaseAgent):
    async def execute(self, state: dict) -> dict:
        """
        1. Evaluate condition from config
        2. Update state with decision result
        3. Return updated state
        
        Used for: checking email counts, response status, etc.
        """
```

### Phase 5: Tools Implementation (Priority: High)

#### 5.1 Base Tool (`src/tools/base_tool.py`)
```python
from langchain.tools import BaseTool

class BaseCustomTool(BaseTool):
    def __init__(self, tool_config: dict):
        self.config = tool_config
    
    def _run(self, *args, **kwargs):
        """Synchronous execution"""
        raise NotImplementedError
    
    async def _arun(self, *args, **kwargs):
        """Async execution"""
        raise NotImplementedError
```

#### 5.2 Email Tool (`src/tools/email_tool.py`)
```python
class EmailTool(BaseCustomTool):
    name = "email_tool"
    description = "Send and receive emails, check inbox"
    
    async def send_email(self, to: str, subject: str, body: str, attachments: list = None):
        """Send email using SendGrid API"""
    
    async def check_inbox(self, email: str, since_date: str):
        """Check for responses in inbox"""
    
    async def read_email(self, email_id: str):
        """Read specific email"""
```

#### 5.3 CRM Tool (`src/tools/crm_tool.py`)
```python
class CRMTool(BaseCustomTool):
    name = "crm_tool"
    description = "Interact with CRM system"
    
    async def get_lead(self, lead_id: str) -> dict:
        """Fetch lead from CRM"""
    
    async def update_lead(self, lead_id: str, fields: dict):
        """Update lead fields"""
    
    async def create_task(self, lead_id: str, task_data: dict):
        """Create task for sales rep"""
    
    async def log_activity(self, lead_id: str, activity: dict):
        """Log activity in CRM"""
```

### Phase 6: Polling Agents (Priority: High)

#### 6.1 Base Polling Agent (`src/polling_agents/base_polling_agent.py`)
```python
import asyncio

class BasePollingAgent:
    def __init__(self, config: dict):
        self.config = config
        self.interval = config.get("polling_interval", 30)
        self.running = False
    
    async def start(self):
        """Start polling loop"""
        self.running = True
        while self.running:
            await self.poll()
            await asyncio.sleep(self.interval)
    
    async def poll(self):
        """Override in subclass"""
        raise NotImplementedError
    
    def stop(self):
        """Stop polling"""
        self.running = False
```

#### 6.2 CRM Polling Agent (`src/polling_agents/crm_polling_agent.py`)
```python
class CRMPollingAgent(BasePollingAgent):
    async def poll(self):
        """
        1. Get assigned workflows from workflow_repository
        2. For each workflow:
           a. Build query from workflow.trigger_conditions
           b. Query CRM database for matching leads
           c. For each lead:
              - Check if workflow already executed
              - If not, add to execution queue
        3. Trigger workflow executor for queued items
        """
```

### Phase 7: Workflow Execution (Priority: High)

#### 7.1 Workflow Executor (`src/execution/workflow_executor.py`)
```python
class WorkflowExecutor:
    def __init__(self, graph_factory, state_manager):
        self.graph_factory = graph_factory
        self.state_manager = state_manager
    
    async def execute(self, workflow_id: str, entity_data: dict):
        """
        1. Load workflow JSON from repository
        2. Build LangGraph using graph_factory
        3. Initialize state with entity_data
        4. Execute graph with state
        5. Handle checkpoints for long-running workflows
        6. Catch errors and retry if needed
        7. Update execution status in database
        8. Return final state
        """
```

#### 7.2 State Manager (`src/execution/state_manager.py`)
```python
class StateManager:
    def __init__(self, checkpoint_store):
        self.checkpoint_store = checkpoint_store
    
    async def save_checkpoint(self, execution_id: str, node_id: str, state: dict):
        """Save checkpoint to database"""
    
    async def load_checkpoint(self, execution_id: str) -> dict:
        """Load last checkpoint for resuming"""
    
    async def get_state(self, execution_id: str) -> dict:
        """Get current state of execution"""
```

### Phase 8: API Layer (Priority: Medium)

#### 8.1 FastAPI Setup (`src/api/main.py`)
```python
from fastapi import FastAPI

app = FastAPI(title="Multi-Agent Workflow Framework")

# Include routers
app.include_router(workflow_routes.router, prefix="/api/workflows")
app.include_router(execution_routes.router, prefix="/api/executions")
app.include_router(monitoring_routes.router, prefix="/api/monitoring")
```

#### 8.2 Workflow Routes (`src/api/routes/workflow_routes.py`)
```python
# Endpoints:
POST   /api/workflows/generate          # Generate workflow from prompt
GET    /api/workflows                   # List all workflows
GET    /api/workflows/{id}              # Get workflow by ID
PUT    /api/workflows/{id}              # Update workflow
DELETE /api/workflows/{id}              # Delete workflow
POST   /api/workflows/{id}/activate     # Activate workflow for polling
POST   /api/workflows/{id}/deactivate   # Deactivate workflow
```

#### 8.3 Execution Routes (`src/api/routes/execution_routes.py`)
```python
# Endpoints:
POST   /api/executions/trigger          # Manually trigger workflow
GET    /api/executions                  # List executions
GET    /api/executions/{id}             # Get execution details
GET    /api/executions/{id}/state       # Get current state
POST   /api/executions/{id}/retry       # Retry failed execution
```

### Phase 9: Example Implementation

#### 9.1 Example: Lead Nurturing Workflow
Create a complete example that demonstrates:
1. User submits prompt for lead nurturing
2. LLM generates workflow JSON
3. Workflow is validated and stored
4. CRM polling agent detects new leads
5. Workflow executes with:
   - LLM-generated emails
   - Material attachments
   - Response monitoring
   - Multiple follow-ups
   - Status updates
6. Final outcome (responded or unresponsive)

### Phase 10: Testing & Documentation (Priority: Medium)

#### 10.1 Unit Tests
- Test workflow generation with various prompts
- Test graph building from JSON
- Test individual agents
- Test tools
- Test validation logic

#### 10.2 Integration Tests
- End-to-end workflow execution
- Polling agent behavior
- Error handling and retries

#### 10.3 Documentation
- API documentation (OpenAPI/Swagger)
- Architecture documentation
- Setup instructions
- Configuration guide
- Example workflows

## Key Implementation Requirements

### 1. Error Handling
- Implement retry logic with exponential backoff
- Graceful degradation for tool failures
- Comprehensive error logging
- Error recovery in long-running workflows

### 2. State Management
- Persist state at each node execution
- Support workflow resume from checkpoint
- Handle concurrent executions safely

### 3. Monitoring & Logging
- Log every workflow execution step
- Track execution metrics (duration, success rate)
- Alert on failures
- Dashboard for monitoring active workflows

### 4. Configuration
- All configurations should be in config files or environment variables
- Support hot-reload for workflow changes
- Pluggable tool and agent registration

### 5. Performance
- Async/await throughout for non-blocking operations
- Connection pooling for database
- Rate limiting for external APIs
- Concurrent execution pool with limits

## Example Configuration Files

### config/tools_metadata.json
```json
{
  "tools": [
    {
      "name": "email_tool",
      "description": "Send and receive emails",
      "functions": ["send_email", "read_email", "check_inbox"],
      "parameters": {
        "send_email": ["to", "subject", "body", "attachments"]
      }
    },
    {
      "name": "crm_tool",
      "description": "Interact with CRM system",
      "functions": ["get_lead", "update_lead", "create_task"],
      "parameters": {
        "update_lead": ["lead_id", "fields"]
      }
    }
  ]
}
```

### config/example_workflows.json
```json
{
  "examples": [
    {
      "name": "Simple Email Follow-up",
      "workflow": {
        "nodes": [...],
        "edges": [...]
      }
    }
  ]
}
```

## Deployment Instructions

### 1. Docker Setup
```yaml
# docker-compose.yml
services:
  postgres:
    image: postgres:15
    environment:
      POSTGRES_DB: workflows
      POSTGRES_USER: admin
      POSTGRES_PASSWORD: password
  
  redis:
    image: redis:7-alpine
  
  app:
    build: .
    depends_on:
      - postgres
      - redis
    environment:
      DATABASE_URL: postgresql://admin:password@postgres:5432/workflows
      REDIS_URL: redis://redis:6379
```

### 2. Environment Variables
```
ANTHROPIC_API_KEY=your_key_here
DATABASE_URL=postgresql://...
REDIS_URL=redis://...
SENDGRID_API_KEY=your_sendgrid_key
LOG_LEVEL=INFO
```

## Success Criteria

1. ✅ User can submit a prompt and get a valid workflow JSON
2. ✅ Workflow can be stored and retrieved from database
3. ✅ LangGraph is built dynamically from JSON
4. ✅ Polling agents detect matching entities and trigger workflows
5. ✅ Workflows execute with LLM-generated content
6. ✅ State is persisted and resumable
7. ✅ Multiple workflows can run concurrently
8. ✅ Failed workflows can be retried
9. ✅ Complete monitoring and logging
10. ✅ API is documented and testable

## Priority Order for Implementation

1. **Core Setup** - Configuration, Database, Logging
2. **Workflow Generation** - Prompt building, LLM integration, Validation
3. **Graph Builder** - JSON to LangGraph conversion
4. **Agents & Tools** - At least Email, CRM, Analysis agents
5. **Polling Agents** - CRM polling agent
6. **Workflow Execution** - Execute workflows end-to-end
7. **API Layer** - REST API for all operations
8. **Testing** - Comprehensive tests
9. **Monitoring** - Dashboards and alerts
10. **Documentation** - Complete user guide

---

## Getting Started Command
After implementation, the system should start with:
```bash
python main.py --start-polling-agents --start-api
```

This will:
1. Start all polling agents in background
2. Start FastAPI server
3. Begin monitoring for workflow triggers

## Notes
- Use async/await throughout for better performance
- Implement proper connection pooling
- Add comprehensive logging at each step
- Follow Python best practices (type hints, docstrings)
- Use Pydantic for all data validation
- Implement proper error boundaries
- Add metrics and monitoring hooks