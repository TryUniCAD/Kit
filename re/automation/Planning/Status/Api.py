import json
import os
import subprocess
from pathlib import Path


def graphql(query, variables, token=None):
    environment = dict(os.environ)
    if token is not None:
        if not token or len(token) > 4096 or any(char.isspace() for char in token):
            raise ValueError("Invalid project credential")
        environment["GH_TOKEN"] = token
    process = subprocess.run(
        ["gh", "api", "--hostname", "github.com", "graphql", "--input", "-"],
        input=json.dumps({"query": query, "variables": variables}),
        capture_output=True, text=True, timeout=20, check=False, env=environment,
    )
    if process.returncode:
        detail = process.stderr.strip()
        for secret in (token, environment.get("GH_TOKEN"), environment.get("GITHUB_TOKEN"), environment.get("GH_ENTERPRISE_TOKEN")):
            if secret:
                detail = detail.replace(secret, "[redacted]")
        raise RuntimeError("GitHub project request failed: " + detail[:1500])
    result = json.loads(process.stdout)
    if result.get("errors"):
        raise RuntimeError("GitHub project GraphQL request rejected: " + "; ".join(str(row.get("type", "API error")) for row in result["errors"]))
    return result["data"]


def credential(path):
    return None if path is None else Path(path).read_text(encoding="utf-8-sig").strip()
