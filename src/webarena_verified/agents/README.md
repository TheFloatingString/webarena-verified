# WebArena Verified Agents

This module provides autonomous agents for executing WebArena Verified tasks.

## Agents

### [ClaudeCodeAgent](claude_code_agent.py)

Uses **Claude Code** (Anthropic's CLI tool) to autonomously complete web tasks.

```python
from webarena_verified.agents import ClaudeCodeAgent, ClaudeCodeAgentConfig

config = ClaudeCodeAgentConfig(
    model="claude-opus-4-6",
    timeout=300,
)
agent = ClaudeCodeAgent(config)
response = await agent.execute(task)
```

**Features:**
- CLI-based execution
- Direct browser control
- Local execution
- Simple setup

**Installation:**
```bash
npm install -g claude-code
export ANTHROPIC_API_KEY="sk-ant-..."
```

See [Claude Code Integration](../../docs/claude_code_integration.md) for details.

---

### [Terminus2Agent](terminus_agent.py)

Uses **Terminus-2** (Warp's terminal agent) for distributed task execution.

```python
from webarena_verified.agents import Terminus2Agent, Terminus2AgentConfig

config = Terminus2AgentConfig(
    endpoint="http://localhost:8000",
    model="claude-opus-4-6",
)
agent = Terminus2Agent(config)
response = await agent.execute(task)
```

**Features:**
- Server-based execution
- Parallel task processing
- Remote execution support
- Production-ready

**Installation:**
```bash
npm install -g @warp-dev/terminus-2
terminus-2 server start
export ANTHROPIC_API_KEY="sk-ant-..."
```

See [Terminus-2 Integration](../../docs/terminus2_integration.md) for details.

---

## Common Interface

All agents implement the same interface:

```python
class Agent:
    async def execute(task: WebArenaVerifiedTask) -> FinalAgentResponse:
        """Execute a WebArena task and return structured response."""
        ...
```

This allows easy switching between agents:

```python
# Swap agents with minimal code changes
agent = ClaudeCodeAgent()  # or Terminus2Agent()
response = await agent.execute(task)
```

## Usage

### Single Task

```python
import asyncio
from webarena_verified import WebArenaVerified
from webarena_verified.agents import ClaudeCodeAgent

async def main():
    webarena = WebArenaVerified()
    task = webarena.get_task(1)
    
    agent = ClaudeCodeAgent()
    response = await agent.execute(task)
    
    result = webarena.eval_task(task, response)
    print(f"Passed: {result.pass_}")

asyncio.run(main())
```

### Batch Evaluation

```python
import asyncio
from webarena_verified import WebArenaVerified
from webarena_verified.agents import ClaudeCodeAgent

async def evaluate_batch(task_ids: list[int]):
    webarena = WebArenaVerified()
    agent = ClaudeCodeAgent()
    
    passed = 0
    for task_id in task_ids:
        task = webarena.get_task(task_id)
        response = await agent.execute(task)
        result = webarena.eval_task(task, response)
        
        if result.pass_:
            passed += 1
            print(f"✓ Task {task_id}")
        else:
            print(f"✗ Task {task_id}")
    
    print(f"Success: {passed}/{len(task_ids)}")

asyncio.run(evaluate_batch(list(range(1, 11))))
```

## Response Format

All agents return `FinalAgentResponse`:

```python
from webarena_verified.types.agent_response import (
    FinalAgentResponse,
    MainObjectiveType,
    Status,
)

response = FinalAgentResponse(
    task_type=MainObjectiveType.RETRIEVE,  # RETRIEVE, MUTATE, NAVIGATE
    status=Status.SUCCESS,                  # SUCCESS or error code
    retrieved_data=["item1", "item2"],      # For RETRIEVE tasks
    error_details=None,                     # If status != SUCCESS
)
```

## Configuration

### ClaudeCodeAgentConfig

```python
ClaudeCodeAgentConfig(
    model="claude-opus-4-6",        # Claude model
    max_iterations=10,              # Max browser actions
    timeout=300,                    # Seconds
    headless=True,                  # Browser visibility
    viewport_width=1280,            # Screen width
    viewport_height=720,            # Screen height
    api_key=None,                   # Uses ANTHROPIC_API_KEY env var
)
```

### Terminus2AgentConfig

```python
Terminus2AgentConfig(
    endpoint="http://localhost:8000",  # Terminus-2 server URL
    model="claude-opus-4-6",           # Claude model
    timeout=300,                       # Task timeout
    browser_timeout=30,                # Browser action timeout
    max_actions=50,                    # Max actions per task
    use_local=True,                    # Use local instance
)
```

## Choosing an Agent

| Use Case | Agent | Reason |
|----------|-------|--------|
| Testing/Development | Claude Code | Simple setup |
| Small batch (< 100) | Claude Code | Sufficient speed |
| Large batch (> 1000) | Terminus-2 | Parallel execution |
| Production | Terminus-2 | Server infrastructure |

See [Agents Comparison Guide](../../docs/agents_comparison.md) for detailed comparison.

## Error Handling

```python
try:
    response = await agent.execute(task)
    
    # Check response status
    if response.status == Status.SUCCESS:
        print(f"Completed: {response.retrieved_data}")
    else:
        print(f"Error: {response.error_details}")
        
except Exception as e:
    print(f"Execution failed: {e}")
```

## Extending the Agents

To create a new agent:

```python
from webarena_verified.agents.base import BaseAgent
from webarena_verified.types.agent_response import FinalAgentResponse
from webarena_verified.types.task import WebArenaVerifiedTask

class MyAgent(BaseAgent):
    async def execute(
        self,
        task: WebArenaVerifiedTask,
    ) -> FinalAgentResponse:
        # Implement task execution logic
        pass

# Use it
agent = MyAgent()
response = await agent.execute(task)
```

## Documentation

- [Claude Code Integration](../../docs/claude_code_integration.md)
- [Terminus-2 Integration](../../docs/terminus2_integration.md)
- [Agents Comparison Guide](../../docs/agents_comparison.md)
- [WebArena Verified Documentation](../../README.md)

## Requirements

- Python 3.11+
- asyncio
- Claude model API access
- Either Claude Code or Terminus-2 installed

## License

See main repository LICENSE
