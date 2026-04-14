# Terminus-2 Integration

WebArena Verified now supports **Terminus-2** (Warp's terminal-based agent) for executing web automation tasks.

## Overview

Terminus-2 is Warp's intelligent agent that:
- Controls web browsers and terminals
- Executes complex workflows
- Handles both web and CLI-based tasks
- Provides robust error handling and recovery

This integration allows you to:
- Execute WebArena Verified tasks using Terminus-2
- Leverage Terminus-2's capabilities for advanced web automation
- Get structured responses compatible with webarena-verified's evaluation system

## Installation

### 1. Install Terminus-2

```bash
# via npm
npm install -g @warp-dev/terminus-2

# via pip (if available)
pip install terminus-2
```

Verify installation:

```bash
terminus-2 --version
```

### 2. Start Terminus-2 Server

Terminus-2 needs to run as a service:

```bash
# Start the server (runs on http://localhost:8000 by default)
terminus-2 server start

# Or in the background
terminus-2 server start &
```

### 3. Set Anthropic API Key

```bash
export ANTHROPIC_API_KEY="sk-ant-..."
```

## Quick Start

### Basic Usage

```python
import asyncio
from webarena_verified import WebArenaVerified
from webarena_verified.agents import Terminus2Agent, Terminus2AgentConfig

async def main():
    # Load a task
    webarena = WebArenaVerified()
    task = webarena.get_task(task_id=1)
    
    # Create and run agent
    config = Terminus2AgentConfig(
        endpoint="http://localhost:8000",
        model="claude-opus-4-6",
    )
    agent = Terminus2Agent(config)
    response = await agent.execute(task)
    
    # Evaluate results
    result = webarena.eval_task(task, response)
    print(f"Task passed: {result.pass_}")

asyncio.run(main())
```

### Configuration

```python
from webarena_verified.agents import Terminus2AgentConfig

config = Terminus2AgentConfig(
    endpoint="http://localhost:8000",  # Terminus-2 server URL
    model="claude-opus-4-6",            # Claude model
    timeout=300,                        # Task timeout in seconds
    browser_timeout=30,                 # Browser action timeout
    max_actions=50,                     # Max actions per task
    use_local=True,                     # Use local Terminus-2 instance
)
```

## Batch Evaluation

```python
import asyncio
from webarena_verified import WebArenaVerified
from webarena_verified.agents import Terminus2Agent

async def evaluate_batch(task_ids: list[int]):
    webarena = WebArenaVerified()
    agent = Terminus2Agent()
    
    results = []
    for task_id in task_ids:
        task = webarena.get_task(task_id)
        response = await agent.execute(task)
        eval_result = webarena.eval_task(task, response)
        
        results.append({
            "task_id": task_id,
            "passed": eval_result.pass_,
        })
    
    return results

# Evaluate tasks 1-10
results = asyncio.run(evaluate_batch(list(range(1, 11))))
passed = sum(1 for r in results if r["passed"])
print(f"Passed: {passed}/{len(results)}")
```

## How It Works

### 1. Session Management

Each task execution:
- Initializes a new Terminus-2 session
- Executes task steps
- Cleans up the session

### 2. Task Execution Flow

1. **Instruction Building**: Constructs a detailed instruction from the task
2. **Remote Execution**: Sends instruction to Terminus-2 server
3. **Action Loop**: Terminus-2 performs browser/CLI actions as needed
4. **Result Parsing**: Converts Terminus-2 output to FinalAgentResponse

### 3. Response Format

The agent returns a structured response:

```json
{
  "task_type": "RETRIEVE",
  "status": "SUCCESS",
  "retrieved_data": ["item1", "item2"],
  "error_details": null
}
```

## Task Types

### RETRIEVE
Extract data from web pages or systems:
- Search for products, articles, information
- Return list of items in specified format
- Example: Get top 5 search results

### MUTATE
Create, update, or delete data:
- Fill and submit forms
- Create accounts or posts
- Modify existing data
- Status SUCCESS if action completes

### NAVIGATE
Navigate to pages or verify location:
- Go to specific URL
- Verify page is displayed
- Status SUCCESS if navigation completes

## Error Handling

The agent returns structured error responses:

```python
FinalAgentResponse(
    task_type=MainObjectiveType.RETRIEVE,
    status=Status.NOT_FOUND_ERROR,
    error_details="Target element not found",
)
```

Possible status values:
- `SUCCESS`: Task completed
- `NOT_FOUND_ERROR`: Target not found
- `PERMISSION_DENIED_ERROR`: Access denied
- `ACTION_NOT_ALLOWED_ERROR`: Action not supported
- `DATA_VALIDATION_ERROR`: Invalid input
- `UNKNOWN_ERROR`: Unexpected failure

## Advanced Usage

### Custom Endpoint

Connect to a remote Terminus-2 instance:

```python
config = Terminus2AgentConfig(
    endpoint="https://terminus-2.example.com",
)
```

### Longer Timeouts

For complex tasks:

```python
config = Terminus2AgentConfig(
    timeout=600,           # 10 minutes
    browser_timeout=60,    # 1 minute per action
)
```

### Higher Action Limits

Allow more browser interactions:

```python
config = Terminus2AgentConfig(
    max_actions=100,  # Instead of default 50
)
```

### Model Selection

Use different Claude models:

```python
config = Terminus2AgentConfig(
    model="claude-sonnet-4-6",  # Faster, cheaper
)
```

## Troubleshooting

### Terminus-2 Server Not Running

```bash
# Check if server is running
curl http://localhost:8000/health

# Start server if not running
terminus-2 server start
```

### Connection Timeout

Increase browser timeout:

```python
config = Terminus2AgentConfig(
    browser_timeout=60,  # Increase from default 30
    timeout=600,         # Increase overall timeout
)
```

### API Key Not Found

```bash
# Verify API key is set
echo $ANTHROPIC_API_KEY

# If not set, configure it
export ANTHROPIC_API_KEY="your-key-here"
```

### Task Exceeds Max Actions

Increase max actions:

```python
config = Terminus2AgentConfig(
    max_actions=100,  # Increase from 50
)
```

## Performance Tips

1. **Use appropriate model**: Opus for complex tasks, Sonnet for simple ones
2. **Set realistic timeouts**: Too short causes failures, too long wastes time
3. **Batch similar tasks**: Reuse sessions when possible
4. **Monitor resource usage**: Ensure adequate memory and CPU

## Comparison: Claude Code vs Terminus-2

| Feature | Claude Code | Terminus-2 |
|---------|-------------|-----------|
| Installation | NPM/pip | NPM/pip |
| Execution | CLI invocation | HTTP API |
| Server | Optional | Required |
| Browser control | Yes | Yes |
| Terminal access | Yes | Yes |
| Response format | JSON | JSON |
| Concurrency | Sequential | Parallel (via server) |

## See Also

- [Terminus-2 Documentation](https://www.warp.dev/terminus)
- [WebArena Verified Documentation](../README.md)
- [Claude Code Integration](claude_code_integration.md)
- [Agent Comparison Guide](agents_comparison.md)
