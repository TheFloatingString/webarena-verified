# Claude Code Integration

WebArena Verified now supports **Claude Code** as a web agent for autonomously executing tasks.

## Overview

Claude Code is Anthropic's CLI tool for code work and web automation. This integration allows you to:

- Execute WebArena Verified tasks using Claude Code's browser control capabilities
- Leverage Claude's reasoning for complex web automation workflows
- Get structured responses compatible with webarena-verified's evaluation system
- Run tasks with configurable models, timeouts, and browser settings

## Installation

Claude Code must be installed and available in your PATH:

```bash
# Install Claude Code (if not already installed)
npm install -g claude-code
# or
pip install claude-code
```

Verify installation:

```bash
claude-code --version
```

## Quick Start

### Basic Usage

```python
import asyncio
from webarena_verified import WebArenaVerified
from webarena_verified.agents import ClaudeCodeAgent, ClaudeCodeAgentConfig

async def main():
    # Load a task
    webarena = WebArenaVerified()
    task = webarena.get_task(task_id=1)
    
    # Create and run agent
    config = ClaudeCodeAgentConfig(model="claude-opus-4-6")
    agent = ClaudeCodeAgent(config)
    response = await agent.execute(task)
    
    # Evaluate results
    result = webarena.eval_task(task, response)
    print(f"Task passed: {result.pass_}")

asyncio.run(main())
```

### Configuration

The `ClaudeCodeAgentConfig` class supports:

```python
from webarena_verified.agents import ClaudeCodeAgentConfig

config = ClaudeCodeAgentConfig(
    model="claude-opus-4-6",        # Claude model to use
    max_iterations=10,               # Max browser interactions
    timeout=300,                     # Timeout in seconds
    headless=True,                   # Run browser in headless mode
    viewport_width=1280,             # Browser viewport width
    viewport_height=720,             # Browser viewport height
    api_key=None,                    # Anthropic API key (uses env var if not provided)
)
```

## How It Works

1. **Task Parsing**: The agent receives a WebArena task with:
   - Natural language intent
   - Starting URLs
   - Expected output format
   - List of platforms involved

2. **Prompt Generation**: A comprehensive prompt is built including:
   - Task instructions
   - Expected response format
   - Guidance for data extraction
   - Platform-specific context

3. **Claude Code Execution**: The agent:
   - Invokes Claude Code CLI with the task prompt
   - Controls a web browser to navigate and interact with websites
   - Extracts data according to specifications
   - Handles authentication and complex workflows

4. **Response Formatting**: The agent returns a `FinalAgentResponse` containing:
   - `task_type`: RETRIEVE, MUTATE, or NAVIGATE
   - `status`: SUCCESS or specific error code
   - `retrieved_data`: Extracted data for RETRIEVE tasks
   - `error_details`: Error explanation if applicable

## Response Format

The agent returns a structured response that can be directly evaluated:

```python
from webarena_verified.types.agent_response import FinalAgentResponse, MainObjectiveType, Status

response = FinalAgentResponse(
    task_type=MainObjectiveType.RETRIEVE,
    status=Status.SUCCESS,
    retrieved_data=["Product Name 1", "Product Name 2"],
    error_details=None,
)

# Evaluate it
result = webarena.eval_task(task, response)
```

## Task Types

The agent can handle three types of tasks:

### RETRIEVE
Extract data from web pages:
- Search for products, articles, or information
- Return a list of items in specified format
- Example: Get top 3 products in a category

### MUTATE
Create, update, or delete data:
- Fill forms and submit data
- Create accounts or posts
- Modify existing content
- Status is SUCCESS if the action completes

### NAVIGATE
Navigate to specific pages or show information:
- Go to a particular URL
- Verify a page is displayed
- Status is SUCCESS if navigation completes

## Error Handling

The agent returns structured error responses:

```python
FinalAgentResponse(
    task_type=MainObjectiveType.RETRIEVE,
    status=Status.NOT_FOUND_ERROR,
    error_details="Product not found in category",
)
```

Possible status values:
- `SUCCESS`: Task completed successfully
- `NOT_FOUND_ERROR`: Target entity not found
- `PERMISSION_DENIED_ERROR`: Access denied
- `ACTION_NOT_ALLOWED_ERROR`: Action not supported
- `DATA_VALIDATION_ERROR`: Invalid input data
- `UNKNOWN_ERROR`: Unexpected failure

## Batch Evaluation

Run multiple tasks and evaluate results:

```python
import asyncio
from webarena_verified import WebArenaVerified
from webarena_verified.agents import ClaudeCodeAgent

async def evaluate_batch(task_ids: list[int]):
    webarena = WebArenaVerified()
    agent = ClaudeCodeAgent()
    
    results = []
    for task_id in task_ids:
        task = webarena.get_task(task_id)
        response = await agent.execute(task)
        eval_result = webarena.eval_task(task, response)
        
        results.append({
            "task_id": task_id,
            "passed": eval_result.pass_,
            "assertions": len(eval_result.all_assertions),
        })
    
    return results

# Run evaluation
task_ids = list(range(1, 11))  # Tasks 1-10
results = asyncio.run(evaluate_batch(task_ids))
```

## Advanced Usage

### Custom Model

Use a different Claude model:

```python
config = ClaudeCodeAgentConfig(model="claude-sonnet-4-6")
agent = ClaudeCodeAgent(config)
```

### Longer Timeouts

For complex tasks that need more time:

```python
config = ClaudeCodeAgentConfig(timeout=600)  # 10 minutes
agent = ClaudeCodeAgent(config)
```

### Headful Mode

Run with a visible browser for debugging:

```python
config = ClaudeCodeAgentConfig(headless=False)
agent = ClaudeCodeAgent(config)
```

## Troubleshooting

### Claude Code CLI not found

Ensure Claude Code is installed and in your PATH:

```bash
which claude-code
# or on Windows
where claude-code
```

### Tasks timing out

Increase the timeout setting:

```python
config = ClaudeCodeAgentConfig(timeout=600)
```

### API key not recognized

Set the `ANTHROPIC_API_KEY` environment variable:

```bash
export ANTHROPIC_API_KEY="your-api-key"
```

Or pass it directly:

```python
config = ClaudeCodeAgentConfig(api_key="your-api-key")
```

### Poor task completion

Use a more capable model:

```python
config = ClaudeCodeAgentConfig(model="claude-opus-4-6")
```

## Performance Metrics

The integration supports collecting performance metrics:

```python
# Get evaluation statistics
results = webarena.eval_tasks(
    tasks=task_list,
    agent=agent,
)

print(f"Total tasks: {len(results)}")
print(f"Passed: {sum(1 for r in results if r.pass_)}")
print(f"Success rate: {sum(1 for r in results if r.pass_) / len(results) * 100:.1f}%")
```

## See Also

- [WebArena Verified Documentation](../README.md)
- [Agent Response Format](../src/webarena_verified/types/agent_response.py)
- [Task Structure](../src/webarena_verified/types/task.py)
- [Claude Code Documentation](https://github.com/anthropics/claude-code)
