---
name: project-harness-auditor
description: "Audit a software repository on two axes: software development workflow stage and Codex Harness Engineering maturity. Use when asked to review a project, repository, MVP, scaffold, AGENTS/docs/tests/CI readiness, or whether a codebase is agent-readable, executable, verifiable, observable, contract-protected, or ready for Codex-driven work."
---

# Project Harness Auditor

## Purpose

Evaluate any software project along two independent axes:

- Software development workflow stage: from requirement cleanup through iterative expansion.
- Codex Harness Engineering maturity: how readable, executable, verifiable, observable, constrained, and governable the repository is for Codex or other agents.

Use repository evidence, not user claims, as the source of truth. If a file exists but its content is thin, stale, or unrelated, say "文件存在，但阶段证据不足。"

## Workflow

1. Identify the project root. Prefer the user's explicit target; otherwise use the current working directory.
2. Read `references/audit-model.md` before making a final stage or maturity judgment. For very small quick checks, use the gates in this file, then consult the reference if evidence is ambiguous.
3. Run the scanner when local filesystem access is available:

   ```bash
   python3 <skill-dir>/scripts/inspect_project.py <project-root>
   ```

4. Supplement the scanner output by reading the most relevant files directly: `AGENTS.md`, README, docs index, requirements, domain model, architecture, protocol/API docs, implementation plans, command manifests, tests, examples, fixtures, CI, and quality rules.
5. Assign the highest complete software stage and the highest complete Harness level. Explain what prevents the next stage or level.
6. Recommend the next few actions that unlock the next stage or Harness level. Do not propose broad rewrites when a small missing artifact or command would unblock progress.

## Evidence To Inspect

Look for semantic evidence, not only exact filenames. Different projects may call the same artifact by different names.

- Repository map: `AGENTS.md`, README, docs index, contribution docs, workflow docs.
- Requirements: original request, clarified requirements, goals, non-goals, constraints, assumptions, core scenarios, MVP loop, acceptance criteria, open questions.
- Domain model: glossary, core concepts, entity relationships, responsibility boundaries, state machines.
- Architecture: module boundaries, main flow, failure flow, lifecycle, extension points, risk handling.
- Protocols and interfaces: external API, internal interfaces, schemas, fixtures, error structures, timeout semantics.
- Execution: setup, install, run, dev, test, lint, verify, CI commands.
- Feedback: examples, sample input/output, fixtures, logs, traces, metrics, screenshots, DOM snapshots.
- Mechanized constraints: schema validation, contract tests, architecture boundary checks, custom lint, structural tests, data-boundary parsing.
- Governance: regression tests, CI, doc freshness checks, quality scores, technical-debt records, scheduled maintenance or cleanup.

## Software Stage Gates

Use these as hard gates unless the detailed reference gives a stronger project-specific reason:

- Without requirements evidence, do not mark Stage 0 complete.
- Without goals, non-goals, MVP loop, and acceptance criteria, keep the project in Stage 0.
- Without a domain/concept model, report Stage 0 to Stage 1 rather than Stage 1 complete.
- Without architecture evidence, do not mark Stage 2 complete.
- Without protocol/API/interface evidence, do not mark Stage 3 complete.
- Without setup and verify/development commands, do not mark Stage 4 complete.
- Without an end-to-end MVP example, do not mark Stage 5 complete.
- Without contract or regression protection for core behavior, do not mark Stage 6 complete.
- Without independent requirements and validation for expansions, do not call Stage 7 healthy.

Stage names:

- Stage 0: 需求清洗
- Stage 1: 概念建模
- Stage 2: 架构设计
- Stage 3: 协议与接口设计
- Stage 4: 技术选型与工程骨架
- Stage 5: MVP 闭环实现
- Stage 6: 测试验证与契约固化
- Stage 7: 迭代扩展

## Harness Level Gates

Assign the highest fully supported level and name the first missing capability above it.

- Level 0: 无 Harness. Codex cannot understand the project goal from the repository and lacks executable feedback.
- Level 1: 仓库记录系统. The repo has a map, layered docs, and versioned requirements, architecture, plans, or decisions.
- Level 2: 可执行开发入口. Codex can set up, run, test, and verify through repository commands.
- Level 3: 可观测反馈环境. Codex can observe logs, traces, UI state, fixtures, examples, metrics, screenshots, or equivalent feedback.
- Level 4: 机械化约束与契约. Architecture and quality constraints are encoded as schemas, contract tests, structure checks, custom lint, or boundary validation.
- Level 5: 自主闭环与持续治理. The project supports end-to-end agent development loops plus ongoing CI, feedback handling, drift cleanup, and debt governance.

## Output Format

Use this structure for the final audit:

```text
当前软件开发阶段：
  Stage X：阶段名称

当前 Codex Harness 成熟度：
  Level Y：等级名称

判断依据：
  - ...

当前阶段重点：
  - ...

Harness 缺口：
  - ...

下一步建议：
  1. ...
  2. ...
  3. ...

不建议现在做：
  - ...
```

Add these sections only when they materially change the decision:

```text
风险：
  - ...

待确认问题：
  - ...
```

## Resources

- `scripts/inspect_project.py`: deterministic repository evidence scanner. Run it first when possible, then verify important claims by reading files.
- `references/audit-model.md`: full two-axis model, stage definitions, maturity levels, audit inputs, judgment rules, and output requirements.
