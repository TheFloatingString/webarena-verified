# Agent Comparison Guide

WebArena Verified supports multiple agents for web automation. This guide helps you choose the right agent for your use case.

## Supported Agents

### 1. Claude Code Agent

**Best for**: Local development, quick testing, direct CLI invocation

```python
from webarena_verified.agents import ClaudeCodeAgent, ClaudeCodeAgentConfig

config = ClaudeCodeAgentConfig(
    model="claude-opus-4-6",
    timeout=300,
)
agent = ClaudeCodeAgent(config)
response = await agent.execute(task)
```

**Pros:**
- Simple CLI-based execution
- Direct control via `claude-code` command
- Low overhead
- No server required
- Immediate feedback

**Cons:**
- Sequential execution only
- Limited to single machine
- CLI must be in PATH
- No built-in parallelization

**Requirements:**
```bash
npm install -g claude-code
export ANTHROPIC_API_KEY="sk-ant-..."
```

**When to use:**
- Development and testing
- Single-task evaluation
- Local machine with good specs
- Quick prototyping

---

### 2. Terminus-2 Agent

**Best for**: Production deployments, batch evaluation, distributed systems

```python
from webarena_verified.agents import Terminus2Agent, Terminus2AgentConfig

config = Terminus2AgentConfig(
    endpoint="http://localhost:8000",
    model="claude-opus-4-6",
)
agent = Terminus2Agent(config)
response = await agent.execute(task)
```

**Pros:**
- Server-based architecture
- Parallel task execution
- Remote execution support
- Better resource isolation
- Production-ready
- Load balancing capable

**Cons:**
- Requires running server
- More setup complexity
- Network latency
- Server maintenance needed

**Requirements:**
```bash
npm install -g @warp-dev/terminus-2
terminus-2 server start
export ANTHROPIC_API_KEY="sk-ant-..."
```

**When to use:**
- Production evaluation
- Batch processing many tasks
- Distributed systems
- Parallel execution needed
- High availability required

---

## Quick Comparison Table

| Feature | Claude Code | Terminus-2 |
|---------|------------|-----------|
| **Setup Complexity** | ⭐ Simple | ⭐⭐⭐ Moderate |
| **Performance** | ⭐⭐⭐ Local | ⭐⭐⭐⭐ Distributed |
| **Scalability** | ⭐ Single machine | ⭐⭐⭐⭐ Horizontal |
| **Production Ready** | ⭐⭐ | ⭐⭐⭐⭐ |
| **Batch Processing** | ⭐⭐ Sequential | ⭐⭐⭐⭐ Parallel |
| **Resource Usage** | ⭐⭐⭐⭐ Efficient | ⭐⭐⭐ Higher |
| **Debugging** | ⭐⭐⭐⭐ Easy | ⭐⭐ Complex |
| **Cost** | ⭐⭐ (API only) | ⭐⭐⭐ (Server) |

---

## Decision Matrix

### Use Claude Code if:

```python
✓ Evaluating < 100 tasks
✓ Development/testing phase
✓ Single machine execution
✓ Quick iteration needed
✓ Minimal infrastructure
✓ Direct CLI control preferred
```

**Example:**

```python
import asyncio
from webarena_verified import WebArenaVerified
from webarena_verified.agents import ClaudeCodeAgent

async def quick_test():
    webarena = WebArenaVerified()
    agent = ClaudeCodeAgent()
    
    for task_id in [1, 2, 3]:
        task = webarena.get_task(task_id)
        response = await agent.execute(task)
        result = webarena.eval_task(task, response)
        print(f"Task {task_id}: {'✓' if result.pass_ else '✗'}")

asyncio.run(quick_test())
```

### Use Terminus-2 if:

```python
✓ Evaluating > 1000 tasks
✓ Production deployment
✓ Parallel execution needed
✓ Distributed system
✓ High availability required
✓ Load balancing needed
✓ Server infrastructure available
```

**Example:**

```python
import asyncio
from webarena_verified import WebArenaVerified
from webarena_verified.agents import Terminus2Agent, Terminus2AgentConfig

async def batch_evaluation():
    webarena = WebArenaVerified()
    
    config = Terminus2AgentConfig(
        endpoint="http://localhost:8000",
        timeout=600,
        max_actions=100,
    )
    agent = Terminus2Agent(config)
    
    tasks = [webarena.get_task(i) for i in range(1, 1001)]
    results = []
    
    for task in tasks:
        response = await agent.execute(task)
        result = webarena.eval_task(task, response)
        results.append(result.pass_)
    
    passed = sum(results)
    print(f"Passed: {passed}/{len(results)} ({passed*100//len(results)}%)")

asyncio.run(batch_evaluation())
```

---

## Setup Comparison

### Claude Code Setup

```bash
# 1. Install
npm install -g claude-code

# 2. Configure API key
export ANTHROPIC_API_KEY="sk-ant-..."

# 3. Run immediately
python evaluate.py
```

**Setup time:** ~2 minutes

### Terminus-2 Setup

```bash
# 1. Install
npm install -g @warp-dev/terminus-2

# 2. Start server
terminus-2 server start

# 3. Configure API key
export ANTHROPIC_API_KEY="sk-ant-..."

# 4. Configure endpoint
# Default: http://localhost:8000

# 5. Run evaluation
python evaluate.py
```

**Setup time:** ~5 minutes + server startup

---

## Performance Characteristics

### Task Execution Speed

```
Claude Code:
- Local overhead: 100-200ms
- Browser action: 2-5 seconds
- Total per task: 30-60 seconds

Terminus-2:
- Network overhead: 50-100ms
- Browser action: 2-5 seconds
- Server processing: 1-2 seconds
- Total per task: 30-60 seconds
```

### Batch Processing

```
Claude Code (sequential):
- 100 tasks × 45 seconds = 75 minutes

Terminus-2 (parallel, 10 workers):
- 100 tasks / 10 workers × 45 seconds = 7-8 minutes
```

---

## Cost Analysis

### API Costs

Both agents use Claude API, so costs are identical:

```
Tokens × (input_rate + output_rate)

For 1000 tasks, ~50K tokens each:
50,000,000 tokens × $0.003/1M = $150
```

### Infrastructure Costs

**Claude Code:**
- Machine: $0.10-1.00/hour
- Storage: $0.01-0.10/month
- Total: ~$100-200/month

**Terminus-2:**
- Server (t3.medium): $30/month
- Storage: $0.10-1.00/month
- Networking: $0.01-0.10/month
- Total: ~$30-50/month (but can scale)

---

## Troubleshooting Guide

### Claude Code Issues

| Problem | Solution |
|---------|----------|
| `command not found` | Install: `npm install -g claude-code` |
| `401 Unauthorized` | Set API key: `export ANTHROPIC_API_KEY="..."` |
| `timeout` | Increase: `ClaudeCodeAgentConfig(timeout=600)` |
| `slow performance` | Use faster machine |

### Terminus-2 Issues

| Problem | Solution |
|---------|----------|
| Connection refused | Start server: `terminus-2 server start` |
| 500 error | Check server logs |
| Timeout | Increase: `Terminus2AgentConfig(timeout=600)` |
| Memory issues | Increase server resources |

---

## Migration Path

### From Claude Code to Terminus-2

If you start with Claude Code and want to scale:

```python
# Before (Claude Code)
from webarena_verified.agents import ClaudeCodeAgent
agent = ClaudeCodeAgent()

# After (Terminus-2)
from webarena_verified.agents import Terminus2Agent
agent = Terminus2Agent()

# Rest of code remains the same!
```

The interfaces are compatible, so migration requires minimal changes.

---

## Recommendations by Scenario

### Scenario: Rapid Prototyping
**Recommendation:** Claude Code
- Fast setup
- Immediate feedback
- No infrastructure
- Perfect for iteration

### Scenario: Small Batch (< 100 tasks)
**Recommendation:** Claude Code
- Sequential execution is fine
- Lower operational burden
- Easier debugging
- Sufficient performance

### Scenario: Large Batch (> 1000 tasks)
**Recommendation:** Terminus-2
- Parallel execution saves time
- Better resource utilization
- Production infrastructure
- Cost-effective at scale

### Scenario: Production Deployment
**Recommendation:** Terminus-2
- Server-based reliability
- Load balancing
- Monitoring capabilities
- Production SLAs

### Scenario: Research & Benchmarking
**Recommendation:** Claude Code
- Simple setup for researchers
- Focus on algorithms, not ops
- Easy reproduction
- Minimal dependencies

---

## See Also

- [Claude Code Integration](claude_code_integration.md)
- [Terminus-2 Integration](terminus2_integration.md)
- [WebArena Verified Documentation](../README.md)
