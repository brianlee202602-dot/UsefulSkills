#!/usr/bin/env python3
"""Collect repository evidence for the project-harness-auditor skill."""

from __future__ import annotations

import argparse
import json
import os
import re
from pathlib import Path
from typing import Any


SKIP_DIRS = {
    ".git",
    ".hg",
    ".svn",
    ".idea",
    ".vscode",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    ".tox",
    ".venv",
    "venv",
    "env",
    "__pycache__",
    "node_modules",
    "dist",
    "build",
    "coverage",
    ".next",
    ".nuxt",
    "target",
    "project-harness-auditor",
}

TEXT_EXTS = {
    ".adoc",
    ".cfg",
    ".conf",
    ".css",
    ".csv",
    ".env",
    ".go",
    ".graphql",
    ".html",
    ".ini",
    ".java",
    ".js",
    ".json",
    ".jsx",
    ".md",
    ".mdx",
    ".php",
    ".proto",
    ".py",
    ".rb",
    ".rs",
    ".sh",
    ".sql",
    ".toml",
    ".ts",
    ".tsx",
    ".txt",
    ".xml",
    ".yaml",
    ".yml",
}

TEXT_NAMES = {
    "Dockerfile",
    "Makefile",
    "Rakefile",
    "Gemfile",
    "justfile",
    "Justfile",
    "package.json",
    "pyproject.toml",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Scan a repository for software-stage and Codex Harness evidence."
    )
    parser.add_argument("root", nargs="?", default=".", help="Project root to inspect")
    parser.add_argument("--max-files", type=int, default=5000)
    parser.add_argument("--max-bytes", type=int, default=160_000)
    return parser.parse_args()


def rel(path: Path, root: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()


def is_text_file(path: Path) -> bool:
    return path.suffix.lower() in TEXT_EXTS or path.name in TEXT_NAMES


def read_text(path: Path, max_bytes: int) -> str:
    try:
        raw = path.read_bytes()[:max_bytes]
    except OSError:
        return ""
    if b"\x00" in raw:
        return ""
    return raw.decode("utf-8", errors="ignore")


def walk_files(root: Path, max_files: int) -> list[Path]:
    found: list[Path] = []
    for current, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for name in sorted(files):
            found.append(Path(current) / name)
            if len(found) >= max_files:
                return found
    return found


def compact_evidence(items: list[str], limit: int = 8) -> dict[str, Any]:
    unique = list(dict.fromkeys(items))
    return {"present": bool(unique), "evidence": unique[:limit]}


def has_any(text: str, patterns: list[str]) -> bool:
    return any(re.search(pattern, text, flags=re.IGNORECASE) for pattern in patterns)


def find_files(
    records: list[dict[str, str]],
    *,
    path_patterns: list[str] | None = None,
    content_patterns: list[str] | None = None,
    require_docs_like: bool = False,
) -> dict[str, Any]:
    path_patterns = path_patterns or []
    content_patterns = content_patterns or []
    evidence: list[str] = []
    for record in records:
        path = record["path"]
        lower_path = path.lower()
        text = record.get("text_lc", "")
        docs_like = (
            lower_path.endswith((".md", ".mdx", ".adoc", ".txt"))
            or lower_path.startswith("docs/")
            or lower_path.startswith("doc/")
        )
        if require_docs_like and not docs_like:
            continue
        path_hit = has_any(lower_path, path_patterns)
        content_hit = bool(text) and has_any(text, content_patterns)
        if path_hit or content_hit:
            reason = "path" if path_hit else "content"
            evidence.append(f"{path} ({reason})")
    return compact_evidence(evidence)


def parse_make_like_targets(text: str) -> list[str]:
    targets: list[str] = []
    for line in text.splitlines():
        if line.startswith("\t") or line.lstrip().startswith("#"):
            continue
        match = re.match(r"^([A-Za-z0-9_.-]+)\s*:(?![=])", line)
        if match and not match.group(1).startswith("."):
            targets.append(match.group(1))
    return targets


def command_evidence(records: list[dict[str, str]]) -> dict[str, Any]:
    buckets: dict[str, list[str]] = {
        "setup": [],
        "verify": [],
        "test": [],
        "lint": [],
        "run_or_dev": [],
    }
    aliases = {
        "setup": [r"setup", r"bootstrap", r"install", r"init"],
        "verify": [r"verify", r"check", r"ci", r"validate", r"quality"],
        "test": [r"test", r"pytest", r"jest", r"vitest", r"go test", r"cargo test"],
        "lint": [r"lint", r"ruff", r"eslint", r"flake8", r"mypy", r"prettier"],
        "run_or_dev": [r"run", r"dev", r"start", r"serve", r"preview", r"up"],
    }

    for record in records:
        path = record["path"]
        lower_path = path.lower()
        text = record.get("text", "")
        if Path(path).name in {"Makefile", "justfile", "Justfile"}:
            for target in parse_make_like_targets(text):
                for bucket, pats in aliases.items():
                    if has_any(target, pats):
                        buckets[bucket].append(f"{path} target `{target}`")
        if lower_path.endswith("package.json"):
            try:
                scripts = json.loads(text).get("scripts", {})
            except (json.JSONDecodeError, AttributeError):
                scripts = {}
            for script_name, script_cmd in scripts.items():
                haystack = f"{script_name} {script_cmd}"
                for bucket, pats in aliases.items():
                    if has_any(haystack, pats):
                        buckets[bucket].append(f"{path} script `{script_name}`")
        if Path(path).name in {"pyproject.toml", "tox.ini", "noxfile.py"}:
            for bucket, pats in aliases.items():
                if has_any(text, pats):
                    buckets[bucket].append(f"{path} mentions {bucket}")
        if lower_path.startswith("scripts/"):
            for bucket, pats in aliases.items():
                if has_any(lower_path, pats):
                    buckets[bucket].append(path)

    return {name: compact_evidence(items) for name, items in buckets.items()}


def build_report(root: Path, max_files: int, max_bytes: int) -> dict[str, Any]:
    files = walk_files(root, max_files)
    records: list[dict[str, str]] = []
    for path in files:
        record = {"path": rel(path, root)}
        if is_text_file(path):
            text = read_text(path, max_bytes)
            record["text"] = text
            record["text_lc"] = text.lower()
        records.append(record)

    paths_lc = [record["path"].lower() for record in records]
    text_records = [record for record in records if "text" in record]

    docs = {
        "requirements": find_files(
            text_records,
            path_patterns=[r"requirement", r"\bprd\b", r"product.*spec", r"需求"],
            content_patterns=[r"non-goal", r"acceptance criteria", r"\bmvp\b", r"验收", r"非目标", r"约束"],
            require_docs_like=True,
        ),
        "domain_model": find_files(
            text_records,
            path_patterns=[r"domain", r"concept", r"glossary", r"领域", r"概念", r"术语"],
            content_patterns=[r"domain model", r"ubiquitous language", r"state machine", r"状态机"],
            require_docs_like=True,
        ),
        "architecture": find_files(
            text_records,
            path_patterns=[r"architecture", r"\badr\b", r"design", r"架构"],
            content_patterns=[r"module boundary", r"component boundary", r"failure flow", r"模块边界", r"异常流程"],
            require_docs_like=True,
        ),
        "protocol_or_api": find_files(
            text_records,
            path_patterns=[r"api", r"protocol", r"openapi", r"swagger", r"schema", r"proto", r"接口", r"协议"],
            content_patterns=[r"request", r"response", r"error code", r"timeout", r"schema", r"请求", r"响应", r"错误码"],
        ),
        "implementation_plan": find_files(
            text_records,
            path_patterns=[r"plan", r"roadmap", r"milestone", r"todo", r"implementation", r"计划"],
            content_patterns=[r"milestone", r"roadmap", r"next step", r"下一步"],
            require_docs_like=True,
        ),
        "decisions": find_files(
            text_records,
            path_patterns=[r"docs/decisions", r"\badr\b", r"decision", r"决策"],
            content_patterns=[r"status: accepted", r"decision record", r"architecture decision"],
            require_docs_like=True,
        ),
        "quality": find_files(
            text_records,
            path_patterns=[r"quality", r"testing", r"test-strategy", r"质量"],
            content_patterns=[r"quality gate", r"test strategy", r"contract test", r"质量"],
            require_docs_like=True,
        ),
    }

    commands = command_evidence(text_records)

    agent_readability = {
        "agents_file": compact_evidence([p for p in paths_lc if p.endswith("agents.md")]),
        "docs_index": compact_evidence(
            [record["path"] for record in records if record["path"].lower() in {"docs/index.md", "doc/index.md"}]
        ),
        "layered_docs": compact_evidence([p for p in paths_lc if p.startswith("docs/") or p.startswith("doc/")]),
        "versioned_decisions": docs["decisions"],
        "repo_map": find_files(
            text_records,
            path_patterns=[r"^readme\.md$", r"agents\.md", r"workflow", r"contributing"],
            content_patterns=[r"project map", r"repository map", r"docs/index", r"项目地图"],
            require_docs_like=True,
        ),
    }

    feedback = {
        "examples": compact_evidence([record["path"] for record in records if record["path"].lower().startswith("examples/")]),
        "fixtures": compact_evidence([record["path"] for record in records if "fixture" in record["path"].lower()]),
        "sample_io": find_files(
            text_records,
            path_patterns=[r"sample", r"example", r"golden", r"input", r"output"],
            content_patterns=[r"sample input", r"sample output", r"expected output", r"示例输入", r"示例输出"],
        ),
        "logs_or_traces": find_files(
            text_records,
            path_patterns=[r"log", r"trace", r"observability", r"telemetry", r"metric"],
            content_patterns=[r"trace_id", r"span", r"metric", r"structured log", r"日志", r"指标"],
        ),
        "screenshots_or_dom": find_files(
            text_records,
            path_patterns=[r"screenshot", r"snapshot", r"dom"],
            content_patterns=[r"playwright", r"page\.screenshot", r"dom snapshot"],
        ),
    }

    mechanized_constraints = {
        "schema": find_files(
            text_records,
            path_patterns=[r"schema", r"openapi", r"swagger", r"\.proto$", r"graphql"],
            content_patterns=[r"jsonschema", r"zod", r"pydantic", r"marshmallow", r"schema"],
        ),
        "contract_tests": find_files(
            text_records,
            path_patterns=[r"contract", r"pact", r"tests?.*api", r"tests?.*integration"],
            content_patterns=[r"contract test", r"consumer contract", r"provider contract"],
        ),
        "architecture_lints": find_files(
            text_records,
            path_patterns=[r"importlinter", r"depcruise", r"dependency-cruiser", r"architecture.*test", r"boundary"],
            content_patterns=[r"forbidden import", r"layer boundary", r"architecture rule", r"模块边界"],
        ),
        "data_boundary_validation": find_files(
            text_records,
            path_patterns=[r"validator", r"validation", r"schema", r"serializer"],
            content_patterns=[r"parse_obj", r"model_validate", r"z\.object", r"joi\.", r"validate_schema"],
        ),
        "custom_lint": find_files(
            text_records,
            path_patterns=[r"lint", r"rule", r"quality"],
            content_patterns=[r"custom lint", r"eslint-plugin", r"ruff", r"flake8"],
        ),
    }

    governance = {
        "ci": compact_evidence(
            [
                record["path"]
                for record in records
                if record["path"].lower().startswith(".github/workflows/")
                or record["path"].lower() in {".gitlab-ci.yml", "jenkinsfile", "circle.yml"}
            ]
        ),
        "regression_tests": find_files(
            text_records,
            path_patterns=[r"regression", r"golden", r"snapshot"],
            content_patterns=[r"regression", r"golden file", r"snapshot"],
        ),
        "doc_freshness_checks": find_files(
            text_records,
            path_patterns=[r"markdownlint", r"linkcheck", r"docs?.*test", r"freshness"],
            content_patterns=[r"markdownlint", r"lychee", r"link check", r"doc freshness"],
        ),
        "tech_debt_record": find_files(
            text_records,
            path_patterns=[r"debt", r"tech-debt", r"risk", r"backlog"],
            content_patterns=[r"technical debt", r"tech debt", r"known debt", r"技术债"],
            require_docs_like=True,
        ),
        "scheduled_tasks": find_files(
            text_records,
            path_patterns=[r"\.github/workflows", r"cron", r"schedule"],
            content_patterns=[r"schedule:", r"cron:", r"on:\s+schedule"],
        ),
    }

    return {
        "root": str(root),
        "summary": {
            "scanned_files": len(files),
            "text_files": len(text_records),
            "truncated_at_max_files": len(files) >= max_files,
        },
        "docs": docs,
        "commands": commands,
        "agent_readability": agent_readability,
        "feedback": feedback,
        "mechanized_constraints": mechanized_constraints,
        "governance": governance,
    }


def main() -> int:
    args = parse_args()
    root = Path(args.root).expanduser().resolve()
    if not root.exists() or not root.is_dir():
        raise SystemExit(f"Project root is not a directory: {root}")
    report = build_report(root, args.max_files, args.max_bytes)
    print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
