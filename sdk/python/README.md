# tetraveil

Python client SDK for **Tetraveil** ([github.com/KhalidNazih/Tetraveil](https://github.com/KhalidNazih/Tetraveil)) - a 100% free, Apache 2.0 Kubernetes-native security control plane for autonomous AI agents, MCP tools, and LLM workloads.

## Install

```bash
pip install tetraveil
# Or from source:
pip install ./sdk/python
```

## Quickstart

```python
from tetraveil import TetraveilClient, TetraveilSecurityError

tv = TetraveilClient(workload_name="ci-cd-agent", namespace="production")

def execute_agent_tool(tool_name: str, **kwargs):
    try:
        tv.authorize(tool_name)
    except TetraveilSecurityError as err:
        raise PermissionError(f"Blocked by AIWorkloadPolicy: {err}")
    return run_tool(tool_name, **kwargs)
```

Or protect individual tool functions with a decorator:

```python
@tv.protect
def delete_repository(repo_name: str):
    ...
```
