"""
Tetraveil Python SDK
Kubernetes-native security control plane client for AI workloads and MCP agents.
"""

import os
from typing import Optional
import requests


class TetraveilSecurityError(Exception):
    """Raised when an AI tool execution is blocked by Tetraveil AIWorkloadPolicy."""


class TetraveilClient:
    """
    Client for the Tetraveil Tool Authorization Gateway.

    Usage:
        tv = TetraveilClient(workload_name="ci-cd-agent", namespace="production")
        tv.authorize("github.issues.read")
    """

    def __init__(
        self,
        workload_name: str,
        namespace: str = "production",
        gateway_url: Optional[str] = None,
        timeout: float = 5.0,
    ):
        self.workload_name = workload_name
        self.namespace = namespace
        self.timeout = timeout
        self.gateway_url = gateway_url or os.getenv(
            "TETRAVEIL_GATEWAY_URL",
            "http://localhost:9090/authorize",
        )

    def authorize(self, tool_name: str) -> bool:
        """
        Evaluates a tool call dynamically against the cluster's AIWorkloadPolicy.
        Returns True if approved. Raises TetraveilSecurityError if denied (HTTP 403).
        """
        payload = {
            "workloadName": self.workload_name,
            "targetNamespace": self.namespace,
            "requestedTool": tool_name,
        }

        try:
            response = requests.post(self.gateway_url, json=payload, timeout=self.timeout)
        except requests.exceptions.ConnectionError as exc:
            raise ConnectionError(
                f"[Tetraveil] Could not reach Tetraveil Gateway at '{self.gateway_url}'. "
                "Ensure the Tetraveil operator is running."
            ) from exc

        if response.status_code == 200:
            return True
        if response.status_code == 403:
            data = response.json()
            reason = data.get("reason", "Action not approved by AIWorkloadPolicy")
            raise TetraveilSecurityError(f"[Tetraveil 403 Forbidden] {reason}")
        raise RuntimeError(
            f"[Tetraveil] Gateway returned unexpected HTTP status {response.status_code}: {response.text}"
        )

    def protect(self, func):
        """Decorator to automatically guard a tool function with Tetraveil."""
        def wrapper(*args, **kwargs):
            self.authorize(func.__name__)
            return func(*args, **kwargs)
        return wrapper
