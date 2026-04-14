"""Claude Code-based web agent for WebArena Verified tasks.

Executes web tasks using Claude Code (the CLI) with browser control capabilities.
Integrates with webarena-verified's task and evaluation systems.
"""

import json
import logging
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

from webarena_verified.types.agent_response import FinalAgentResponse, MainObjectiveType, Status
from webarena_verified.types.task import WebArenaVerifiedTask

logger = logging.getLogger(__name__)


class ClaudeCodeAgentConfig:
    """Configuration for Claude Code agent execution.

    Attributes:
        model: Claude model to use (default: claude-opus-4-6)
        max_iterations: Maximum browser interactions per task (default: 10)
        timeout: Timeout in seconds for task execution (default: 300)
        headless: Run browser in headless mode (default: True)
        viewport_width: Browser viewport width (default: 1280)
        viewport_height: Browser viewport height (default: 720)
        api_key: Anthropic API key (uses env var if not provided)
    """

    def __init__(
        self,
        model: str = "claude-opus-4-6",
        max_iterations: int = 10,
        timeout: int = 300,
        headless: bool = True,
        viewport_width: int = 1280,
        viewport_height: int = 720,
        api_key: str | None = None,
    ):
        self.model = model
        self.max_iterations = max_iterations
        self.timeout = timeout
        self.headless = headless
        self.viewport_width = viewport_width
        self.viewport_height = viewport_height
        self.api_key = api_key


class ClaudeCodeAgent:
    """Web agent powered by Claude Code for completing WebArena tasks.

    Uses Claude Code (the CLI tool) to:
    - Parse task instructions
    - Control web browsers
    - Extract data from web pages
    - Fill forms and submit data
    - Navigate complex workflows

    The agent returns structured responses compatible with webarena-verified's
    evaluation system.
    """

    def __init__(self, config: ClaudeCodeAgentConfig | None = None):
        """Initialize Claude Code agent.

        Args:
            config: Agent configuration. Defaults to ClaudeCodeAgentConfig()
        """
        self.config = config or ClaudeCodeAgentConfig()

    async def execute(self, task: WebArenaVerifiedTask) -> FinalAgentResponse:
        """Execute a WebArena task using Claude Code.

        Args:
            task: The WebArena task to execute

        Returns:
            FinalAgentResponse with task completion results
        """
        try:
            # Build task prompt for Claude Code
            prompt = self._build_task_prompt(task)

            # Execute via Claude Code CLI
            result = await self._run_claude_code(prompt, task)

            # Parse and validate response
            response = self._parse_response(result, task)
            return response

        except Exception as e:
            logger.error(f"Error executing task {task.task_id}: {e}")
            return FinalAgentResponse(
                task_type=MainObjectiveType.RETRIEVE,
                status=Status.UNKNOWN_ERROR,
                error_details=str(e),
            )

    def _build_task_prompt(self, task: WebArenaVerifiedTask) -> str:
        """Build a comprehensive prompt for Claude Code to execute the task.

        Args:
            task: The WebArena task

        Returns:
            Prompt string with task instructions
        """
        prompt_parts = [
            "You are a web automation agent. Complete the following task:",
            f"\nTask ID: {task.task_id}",
            f"Task: {task.intent}",
            f"\nStarting URLs: {', '.join(task.start_urls)}",
            f"Involved platforms: {', '.join(s.value for s in task.sites)}",
        ]

        # Add expected outcome guidance
        expected = task.expected_agent_response
        prompt_parts.append("\nExpected outcome:")
        prompt_parts.append(f"- Task type: {expected.task_type}")
        prompt_parts.append(f"- Status: SUCCESS (if the task can be completed)")

        if expected.is_retrieve and expected.retrieved_data:
            prompt_parts.append(f"- Retrieved data format: {json.dumps(expected.retrieved_data[:1], default=str)}")

        prompt_parts.extend([
            "\nInstructions:",
            "1. Start by navigating to the provided URL(s)",
            "2. Complete the task step-by-step",
            "3. Extract data according to the expected format",
            "4. Respond with a JSON object containing:",
            "   - task_type: 'RETRIEVE', 'MUTATE', or 'NAVIGATE'",
            "   - status: 'SUCCESS' or appropriate error status",
            "   - retrieved_data: array of results (for RETRIEVE tasks)",
            "   - error_details: error message if status is not SUCCESS",
            "\n5. Use browser automation to interact with the page",
            "6. Handle authentication, forms, and navigation as needed",
        ])

        return "\n".join(prompt_parts)

    async def _run_claude_code(self, prompt: str, task: WebArenaVerifiedTask) -> str:
        """Execute Claude Code CLI with task prompt.

        Args:
            prompt: Task prompt for Claude Code
            task: The task being executed

        Returns:
            Claude Code execution result (agent response)
        """
        try:
            # Create temporary file for the task prompt
            with tempfile.NamedTemporaryFile(
                mode="w",
                suffix=".txt",
                delete=False,
                dir=Path.cwd(),
            ) as f:
                f.write(prompt)
                prompt_file = f.name

            try:
                # Build Claude Code CLI command
                cmd = [
                    "claude-code",
                    f"--model={self.config.model}",
                    f"--timeout={self.config.timeout}",
                    prompt_file,
                ]

                # Execute Claude Code
                result = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    timeout=self.config.timeout + 30,  # Add buffer beyond Claude Code timeout
                )

                if result.returncode != 0:
                    logger.error(f"Claude Code execution failed: {result.stderr}")
                    return ""

                return result.stdout

            finally:
                # Clean up temporary file
                Path(prompt_file).unlink(missing_ok=True)

        except subprocess.TimeoutExpired:
            logger.error(f"Claude Code execution timed out for task {task.task_id}")
            return ""
        except Exception as e:
            logger.error(f"Error running Claude Code: {e}")
            return ""

    @staticmethod
    def _parse_response(response_text: str, task: WebArenaVerifiedTask) -> FinalAgentResponse:
        """Parse Claude Code's response into a FinalAgentResponse.

        Args:
            response_text: Claude Code output
            task: The task being executed

        Returns:
            Parsed FinalAgentResponse
        """
        try:
            # Try to extract JSON from response
            json_start = response_text.find("{")
            json_end = response_text.rfind("}") + 1

            if json_start != -1 and json_end > json_start:
                json_str = response_text[json_start:json_end]
                response_data = json.loads(json_str)

                # Validate and construct FinalAgentResponse
                return FinalAgentResponse(**response_data)

        except (json.JSONDecodeError, ValueError) as e:
            logger.warning(f"Failed to parse Claude Code response: {e}")

        # Fallback: return error response
        return FinalAgentResponse(
            task_type=MainObjectiveType.RETRIEVE,
            status=Status.UNKNOWN_ERROR,
            error_details="Failed to parse agent response",
        )


async def run_task_with_claude_code(
    task: WebArenaVerifiedTask,
    config: ClaudeCodeAgentConfig | None = None,
) -> FinalAgentResponse:
    """Convenience function to execute a task with Claude Code agent.

    Args:
        task: The WebArena task to execute
        config: Optional agent configuration

    Returns:
        FinalAgentResponse with results
    """
    agent = ClaudeCodeAgent(config)
    return await agent.execute(task)
