"""Web agents for executing WebArena Verified tasks.

This module provides agent implementations that can autonomously complete
web automation tasks from the WebArena benchmark.

Supported agents:
- ClaudeCodeAgent: Uses Claude Code CLI for web automation
- Terminus2Agent: Uses Warp's Terminus-2 for terminal-based task execution
"""

from .claude_code_agent import ClaudeCodeAgent, ClaudeCodeAgentConfig, run_task_with_claude_code
from .terminus_agent import Terminus2Agent, Terminus2AgentConfig, run_task_with_terminus2

__all__ = [
    "ClaudeCodeAgent",
    "ClaudeCodeAgentConfig",
    "run_task_with_claude_code",
    "Terminus2Agent",
    "Terminus2AgentConfig",
    "run_task_with_terminus2",
]
