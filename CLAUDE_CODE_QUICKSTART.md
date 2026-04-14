# Claude Code Integration - Quick Start

WebArena Verified now integrates with **Claude Code** to execute web automation tasks autonomously.

## Setup

### 1. Install Claude Code

```bash
npm install -g claude-code
# or
pip install claude-code
```

Verify: `claude-code --version`

### 2. Set API Key

```bash
export ANTHROPIC_API_KEY="sk-ant-..."
```

### 3. Install webarena-verified with Claude Code support

```bash
pip install webarena-verified anthropic
```

## Basic Usage

```python
import asyncio
from webarena_verified import WebArenaVerified
from webarena_verified.agents import ClaudeCodeAgent, ClaudeCodeAgentConfig

async def main():
    # Load WebArena dataset
    webarena = WebArenaVerified()
    
    # Get a task
    task = webarena.get_task(task_id=1)
    print(f"Task: {task.intent}")
    
    # Configure agent
    config = ClaudeCodeAgentConfig(
        model="claude-opus-4-6",
        timeout=300,
    )
    
    # Execute task
    agent = ClaudeCodeAgent(config)
    response = await agent.execute(task)
    
    # Evaluate
    result = webarena.eval_task(task, response)
    print(f"Success: {result.pass_}")

asyncio.run(main())
```

## Batch Evaluation

```python
import asyncio
from webarena_verified import WebArenaVerified
from webarena_verified.agents import ClaudeCodeAgent

async def evaluate_tasks(task_ids: list[int]):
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
    
    print(f"\nSuccess rate: {passed}/{len(task_ids)} ({passed*100//len(task_ids)}%)")

# Run on tasks 1-10
asyncio.run(evaluate_tasks(list(range(1, 11))))
```

## Run Example

```bash
python examples/claude_code_agent_example.py
```

## Configuration Options

```python
ClaudeCodeAgentConfig(
    model="claude-opus-4-6",      # Model: opus-4-6, sonnet-4-6, haiku-4-5
    max_iterations=10,             # Max browser actions
    timeout=300,                   # Seconds
    headless=True,                 # Browser visibility
    viewport_width=1280,           # Screen resolution
    viewport_height=720,
)
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `claude-code: command not found` | Install: `npm install -g claude-code` |
| `401 Unauthorized` | Set API key: `export ANTHROPIC_API_KEY="..."` |
| Task timeout | Increase timeout: `ClaudeCodeAgentConfig(timeout=600)` |
| Poor performance | Use better model: `model="claude-opus-4-6"` |

## Next Steps

- See [Full Documentation](docs/claude_code_integration.md) for advanced usage
- Check [Example](examples/claude_code_agent_example.py) for working code
- Review [Task Format](src/webarena_verified/types/task.py) to understand task structure
- Explore [Response Format](src/webarena_verified/types/agent_response.py) for evaluation

---

**Claude Code Integration** • WebArena Verified v2.0+
