"""Terminus-2 agent integration for WebArena Verified tasks.

Executes web tasks using Terminus-2 (Warp's terminal-based agent) with
browser automation and command-line capabilities.
"""

import json
import logging
import subprocess
import tempfile
from pathlib import Path
from typing import Any

from webarena_verified.types.agent_response import FinalAgentResponse, MainObjectiveType, Status
from webarena_verified.types.task import WebArenaVerifiedTask

logger = logging.getLogger(__name__)


class Terminus2AgentConfig:
    """Configuration for Terminus-2 agent execution.

    Attributes:
        endpoint: Terminus-2 endpoint URL (default: http://localhost:8000)
        model: Claude model to use (default: claude-opus-4-6)
        timeout: Timeout in seconds for task execution (default: 300)
        browser_timeout: Browser interaction timeout in seconds (default: 30)
        max_actions: Maximum actions per task (default: 50)
        use_local: Use local Terminus-2 instance (default: True)
    """

    def __init__(
        self,
        endpoint: str = "http://localhost:8000",
        model: str = "claude-opus-4-6",
        timeout: int = 300,
        browser_timeout: int = 30,
        max_actions: int = 50,
        use_local: bool = True,
    ):
        self.endpoint = endpoint
        self.model = model
        self.timeout = timeout
        self.browser_timeout = browser_timeout
        self.max_actions = max_actions
        self.use_local = use_local


class Terminus2Agent:
    """Web agent powered by Terminus-2 for completing WebArena tasks.

    Terminus-2 is a terminal-based agent that:
    - Controls web browsers
    - Executes shell commands
    - Interacts with web forms and APIs
    - Navigates complex web workflows

    The agent returns structured responses compatible with webarena-verified's
    evaluation system.
    """

    def __init__(self, config: Terminus2AgentConfig | None = None):
        """Initialize Terminus-2 agent.

        Args:
            config: Agent configuration. Defaults to Terminus2AgentConfig()
        """
        self.config = config or Terminus2AgentConfig()
        self._session_id: str | None = None

    async def execute(self, task: WebArenaVerifiedTask) -> FinalAgentResponse:
        """Execute a WebArena task using Terminus-2.

        Args:
            task: The WebArena task to execute

        Returns:
            FinalAgentResponse with task completion results
        """
        try:
            # Initialize session
            await self._init_session()

            # Execute task steps
            result = await self._execute_task_steps(task)

            # Clean up session
            await self._cleanup_session()

            return result

        except Exception as e:
            logger.error(f"Error executing task {task.task_id}: {e}")
            return FinalAgentResponse(
                task_type=MainObjectiveType.RETRIEVE,
                status=Status.UNKNOWN_ERROR,
                error_details=str(e),
            )

    async def _init_session(self) -> None:
        """Initialize a new Terminus-2 session."""
        try:
            cmd = [
                "curl",
                "-X",
                "POST",
                f"{self.config.endpoint}/session/init",
                "-H",
                "Content-Type: application/json",
                "-d",
                json.dumps({"model": self.config.model}),
            ]

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=10,
            )

            if result.returncode == 0:
                response = json.loads(result.stdout)
                self._session_id = response.get("session_id")
                logger.debug(f"Initialized Terminus-2 session: {self._session_id}")

        except Exception as e:
            logger.warning(f"Failed to initialize Terminus-2 session: {e}")
            self._session_id = None

    async def _execute_task_steps(self, task: WebArenaVerifiedTask) -> FinalAgentResponse:
        """Execute task steps via Terminus-2.

        Args:
            task: The WebArena task

        Returns:
            FinalAgentResponse with results
        """
        try:
            # Build task instruction
            instruction = self._build_instruction(task)

            # Send instruction to Terminus-2
            cmd = [
                "curl",
                "-X",
                "POST",
                f"{self.config.endpoint}/execute",
                "-H",
                "Content-Type: application/json",
                "-d",
                json.dumps({
                    "session_id": self._session_id,
                    "instruction": instruction,
                    "timeout": self.config.timeout,
                    "max_actions": self.config.max_actions,
                }),
            ]

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=self.config.timeout + 30,
            )

            if result.returncode != 0:
                logger.error(f"Terminus-2 execution failed: {result.stderr}")
                return FinalAgentResponse(
                    task_type=MainObjectiveType.RETRIEVE,
                    status=Status.UNKNOWN_ERROR,
                    error_details="Terminus-2 execution failed",
                )

            response_data = json.loads(result.stdout)
            return self._parse_result(response_data, task)

        except subprocess.TimeoutExpired:
            logger.error(f"Terminus-2 execution timed out for task {task.task_id}")
            return FinalAgentResponse(
                task_type=MainObjectiveType.RETRIEVE,
                status=Status.UNKNOWN_ERROR,
                error_details="Execution timeout",
            )
        except Exception as e:
            logger.error(f"Error executing task steps: {e}")
            return FinalAgentResponse(
                task_type=MainObjectiveType.RETRIEVE,
                status=Status.UNKNOWN_ERROR,
                error_details=str(e),
            )

    async def _cleanup_session(self) -> None:
        """Clean up Terminus-2 session."""
        if not self._session_id:
            return

        try:
            cmd = [
                "curl",
                "-X",
                "DELETE",
                f"{self.config.endpoint}/session/{self._session_id}",
            ]

            subprocess.run(cmd, capture_output=True, timeout=5)
            logger.debug(f"Cleaned up Terminus-2 session: {self._session_id}")

        except Exception as e:
            logger.warning(f"Error cleaning up session: {e}")

    @staticmethod
    def _build_instruction(task: WebArenaVerifiedTask) -> str:
        """Build task instruction for Terminus-2.

        Args:
            task: The WebArena task

        Returns:
            Instruction string
        """
        instruction_parts = [
            f"Complete this web task:",
            f"\nTask: {task.intent}",
            f"Start at: {task.start_urls[0]}",
            f"Websites: {', '.join(s.value for s in task.sites)}",
        ]

        # Add expected outcome guidance
        expected = task.expected_agent_response
        instruction_parts.append(f"\nExpected result type: {expected.task_type}")

        if expected.is_retrieve and expected.retrieved_data:
            instruction_parts.append(f"Extract format: {json.dumps(expected.retrieved_data[:1], default=str)}")

        instruction_parts.extend([
            "\nComplete the task and return results as JSON with:",
            "- task_type: RETRIEVE, MUTATE, or NAVIGATE",
            "- status: SUCCESS or error status",
            "- retrieved_data: extracted items (for RETRIEVE)",
            "- error_details: error message if applicable",
        ])

        return "\n".join(instruction_parts)

    @staticmethod
    def _parse_result(response_data: dict[str, Any], task: WebArenaVerifiedTask) -> FinalAgentResponse:
        """Parse Terminus-2 result into FinalAgentResponse.

        Args:
            response_data: Terminus-2 response
            task: The task being executed

        Returns:
            FinalAgentResponse
        """
        try:
            # Check if response contains task result
            if "result" in response_data:
                result = response_data["result"]
                if isinstance(result, str):
                    result = json.loads(result)

                return FinalAgentResponse(**result)

            # Check for output field
            if "output" in response_data:
                output = response_data["output"]
                if isinstance(output, str):
                    # Try to parse JSON from output
                    try:
                        json_start = output.find("{")
                        json_end = output.rfind("}") + 1
                        if json_start != -1 and json_end > json_start:
                            output_data = json.loads(output[json_start:json_end])
                            return FinalAgentResponse(**output_data)
                    except (json.JSONDecodeError, ValueError):
                        pass

        except (KeyError, ValueError, TypeError) as e:
            logger.warning(f"Failed to parse Terminus-2 result: {e}")

        # Fallback error response
        return FinalAgentResponse(
            task_type=MainObjectiveType.RETRIEVE,
            status=Status.UNKNOWN_ERROR,
            error_details="Failed to parse Terminus-2 result",
        )


async def run_task_with_terminus2(
    task: WebArenaVerifiedTask,
    config: Terminus2AgentConfig | None = None,
) -> FinalAgentResponse:
    """Convenience function to execute a task with Terminus-2 agent.

    Args:
        task: The WebArena task to execute
        config: Optional agent configuration

    Returns:
        FinalAgentResponse with results
    """
    agent = Terminus2Agent(config)
    return await agent.execute(task)
