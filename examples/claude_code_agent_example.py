"""Example: Using Claude Code as a WebArena agent.

This example demonstrates how to:
1. Load WebArena Verified tasks
2. Execute them using the Claude Code agent
3. Evaluate the results
"""

import asyncio
import json
from pathlib import Path

from webarena_verified import WebArenaVerified
from webarena_verified.agents import ClaudeCodeAgent, ClaudeCodeAgentConfig


async def run_example():
    """Run a sample task with the Claude Code agent."""

    # Initialize WebArena Verified
    webarena = WebArenaVerified()

    # Load a task (example task ID 1)
    task = webarena.get_task(task_id=1)

    if not task:
        print("Task not found")
        return

    print(f"Task: {task.intent}")
    print(f"Task type: {task.expected_agent_response.task_type}")
    print(f"Platforms: {', '.join(s.value for s in task.sites)}")
    print()

    # Configure Claude Code agent
    config = ClaudeCodeAgentConfig(
        model="claude-opus-4-6",
        max_iterations=10,
        timeout=300,
        headless=True,
    )

    # Create and run agent
    agent = ClaudeCodeAgent(config)
    print("Executing task with Claude Code agent...")
    print("-" * 60)

    response = await agent.execute(task)

    # Display results
    print("Agent Response:")
    print(json.dumps(response.model_dump(), indent=2, default=str))
    print()

    # Evaluate the response
    print("Evaluation:")
    result = webarena.eval_task(task, response)

    print(f"Pass: {result.pass_}")
    print(f"Assertions: {len(result.all_assertions)} total")
    for assertion in result.all_assertions:
        status = "✓" if assertion.status.name == "SUCCESS" else "✗"
        print(f"  {status} {assertion.evaluator_name}")


if __name__ == "__main__":
    asyncio.run(run_example())
