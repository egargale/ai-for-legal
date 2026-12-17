#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Lint CodeBuddy agent tool scopes in this marketplace.

Checks every `<plugin>/agents/*.md` frontmatter:

  1. `name` and `description` exist.
  2. `tools`, when present, uses CodeBuddy tool names (Read, Write, Edit, Grep,
     Glob, Bash, WebFetch, WebSearch, Agent, or `mcp__<server>__<tool>` /
     `mcp__<server>__*`). Bracketed MCP entries are rejected.
  3. No hardcoded `claude-*` model IDs; `model` is omitted so the user's
     CodeBuddy model settings apply.
  4. Orchestrators (agents that delegate via `Agent`) must be read-only: no
     Write, Edit, Bash, or Slack tool.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
BUILTINS = {
    "Read", "Write", "Edit", "Grep", "Glob", "Bash", "WebFetch", "WebSearch",
    "Agent", "Skill", "ToolSearch", "DeferExecuteTool", "NotebookEdit",
    "TaskOutput", "TaskStop",
}
WRITE_TOOLS = {"Write", "Edit", "Bash", "NotebookEdit"}


def parse_frontmatter(text: str) -> dict:
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end == -1:
        return {}
    try:
        return yaml.safe_load(text[3:end]) or {}
    except yaml.YAMLError:
        return {}


def as_list(value) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        v = value.strip()
        if v.startswith("[") and v.endswith("]"):
            try:
                parsed = yaml.safe_load(v)
                if isinstance(parsed, list):
                    return [str(x) for x in parsed]
            except yaml.YAMLError:
                pass
        return [x.strip().strip("\"'") for x in v.split(",") if x.strip()]
    if isinstance(value, list):
        return [str(x) for x in value]
    return [str(value)]


def tool_valid(name: str) -> bool:
    # CodeBuddy normalizes server-name symbols to underscores and treats a
    # service-level `mcp__<server>__*` or an exact tool name as valid.
    if name.startswith("mcp__"):
        return bool(re.match(r"^mcp__[A-Za-z0-9_*]+(__[A-Za-z0-9_*]+)$", name))
    return name in BUILTINS


def lint_agent(path: Path) -> list[str]:
    errs: list[str] = []
    fm = parse_frontmatter(path.read_text())
    rel = path.relative_to(ROOT)
    if not fm.get("name"):
        errs.append(f"{rel}: missing `name`")
    if not fm.get("description"):
        errs.append(f"{rel}: missing `description`")
    if isinstance(fm.get("model"), str) and fm["model"].startswith("claude-"):
        errs.append(f"{rel}: hardcoded claude model id `{fm['model']}`; omit `model`")
    tools = as_list(fm.get("tools"))
    for t in tools:
        if "(" in t or "[" in t:
            errs.append(f"{rel}: bracketed tool entry `{t}` is not supported")
        elif not tool_valid(t):
            errs.append(f"{rel}: unknown tool `{t}`")
    if "Agent" in tools:
        bad = [t for t in tools if t in WRITE_TOOLS or (t.startswith("mcp__") and "slack" in t.lower())]
        if bad:
            errs.append(f"{rel}: orchestrator (has Agent) must not hold write/slack tools: {', '.join(bad)}")
    return errs


def main() -> int:
    agents = sorted(ROOT.glob("*/agents/*.md"))
    if not agents:
        print("no agents found", file=sys.stderr)
        return 2
    all_errs: list[str] = []
    for a in agents:
        all_errs.extend(lint_agent(a))
    if all_errs:
        print("tool-scope lint FAILED:", file=sys.stderr)
        for e in all_errs:
            print(f"  {e}", file=sys.stderr)
        return 1
    print(f"  ✓ tool-scope lint: {len(agents)} agents clean")
    return 0


if __name__ == "__main__":
    sys.exit(main())
