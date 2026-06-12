# UsefulSkills

UsefulSkills 是一个用于分享实用 Codex Skills 的仓库。

这里的 skill 不是普通提示词集合，而是可复用的工作流单元。一个 skill 可以包含执行说明、参考文档、脚本、示例和元数据，让 Codex 在遇到特定任务时加载更稳定、更明确的操作方法。

当前仓库先分享一个 skill：

```text
project-harness-auditor
```

## 当前分享对象

### project-harness-auditor

`project-harness-auditor` 用来审计任意软件项目在两个维度上的状态：

1. 软件开发流程进度
2. Codex Harness Engineering 成熟度

第一个维度判断项目在常规软件开发流程中推进到了哪一步：

```text
Stage 0: 需求清洗
Stage 1: 概念建模
Stage 2: 架构设计
Stage 3: 协议与接口设计
Stage 4: 技术选型与工程骨架
Stage 5: MVP 闭环实现
Stage 6: 测试验证与契约固化
Stage 7: 迭代扩展
```

第二个维度判断这个仓库是否已经成为一个适合 Codex 或其他智能体工作的工程环境：

```text
Level 0: 无 Harness
Level 1: 仓库记录系统
Level 2: 可执行开发入口
Level 3: 可观测反馈环境
Level 4: 机械化约束与契约
Level 5: 自主闭环与持续治理
```

简单说，它检查一个项目是否对智能体足够可读、可导航、可执行、可验证、可观测，并且是否有足够的机械化约束来避免项目在智能体开发过程中漂移。

## 它会检查什么

`project-harness-auditor` 会从仓库中寻找证据，例如：

- `AGENTS.md`、README、docs index、工作流文档、仓库地图
- 需求、目标、非目标、MVP 闭环、验收标准、待决问题
- 领域模型、术语表、核心概念、对象关系、状态机
- 架构文档、模块边界、主流程、异常流程、生命周期、扩展点
- API 或协议文档、schema、fixture、错误结构、timeout 语义
- setup、run、test、lint、verify、CI 等命令入口
- 示例输入输出、日志、trace、指标、截图、DOM snapshot 等反馈信号
- contract tests、schema validation、自定义 lint、架构边界检查、结构测试
- 回归测试、文档新鲜度检查、技术债记录、持续治理任务

它的判断原则是证据优先。用户口头说项目已经进入 MVP、已经架构完成、已经适合 Codex 接手，并不算数；仓库里必须有能支撑这些判断的文件、命令、测试或反馈产物。

## 输出结果

skill 的最终审计输出固定为：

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

必要时还会补充风险和待确认问题。

## 仓库结构

```text
.
├── README.md
├── project-harness-audit-model.md
└── project-harness-auditor/
    ├── SKILL.md
    ├── agents/
    │   └── openai.yaml
    ├── references/
    │   └── audit-model.md
    └── scripts/
        └── inspect_project.py
```

关键文件说明：

- `project-harness-auditor/SKILL.md`：Codex 加载 skill 时读取的主说明文件。
- `project-harness-auditor/references/audit-model.md`：完整的双轴审计模型。
- `project-harness-auditor/scripts/inspect_project.py`：确定性项目扫描脚本，用于输出 JSON 证据。
- `project-harness-audit-model.md`：生成该 skill 的原始模型说明文件。

## 快速使用

可以直接让 Codex 按路径使用这个 skill：

```text
使用 ./project-harness-auditor 这个 skill，审计当前仓库的软件开发阶段和 Codex Harness 成熟度。
```

也可以手动运行扫描脚本：

```bash
python3 project-harness-auditor/scripts/inspect_project.py /path/to/project
```

扫描脚本只负责收集证据并输出 JSON。最终的软件阶段和 Harness 成熟度判断，仍应由 Codex 根据 `SKILL.md` 和 `references/audit-model.md` 综合判断。只看文件名会误判，尤其是那些“文件存在，但内容空洞”的项目。

## 安装到 Codex 自动发现目录

如果想在某个项目中使用这个 skill，可以把它链接到该项目的 `.agents/skills` 目录：

```bash
mkdir -p .agents/skills
ln -s /path/to/UsefulSkills/project-harness-auditor .agents/skills/project-harness-auditor
```

如果想让它对当前用户的多个项目都可用，可以链接到用户级 skills 目录：

```bash
mkdir -p ~/.agents/skills
ln -s /path/to/UsefulSkills/project-harness-auditor ~/.agents/skills/project-harness-auditor
```

之后可以显式调用：

```text
$project-harness-auditor
```

示例：

```text
使用 $project-harness-auditor 审计当前仓库，告诉我它处于哪个软件开发阶段、达到哪个 Harness 成熟度，以及下一步最应该补什么。
```

## 适用场景

`project-harness-auditor` 适合在这些场景下使用：

- 判断项目还处于需求清洗、概念建模、架构设计、MVP 实现，还是测试验证阶段
- 判断仓库是否已经适合让 Codex 稳定参与开发
- 找出缺失的文档、命令入口、测试、契约、fixture 或反馈信号
- 识别项目是否在 MVP 和契约稳定前过早扩展
- 在让 Codex 大规模写代码之前，先判断仓库是否给了智能体足够的上下文和验证闭环

这个 skill 的主要价值不是给项目打一个漂亮标签，而是指出当前最应该补的工程证据。很多项目的问题不是代码写得不够快，而是需求、边界、命令、验证和反馈都不清楚，导致人和智能体都在凭感觉推进。
