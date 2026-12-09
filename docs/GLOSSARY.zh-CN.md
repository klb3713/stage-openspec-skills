# 中文术语表

本表只统一本仓库文档和对话中的中文译法，不改变规则。规则以英文 `SKILL.md`、项目内的 `AGENTS.md` 和 OpenSpec 规格为准。

| English | 建议中文 | 说明 |
|---|---|---|
| Stage | 阶段 / 交付阶段 | 一次较大的交付程序，包含范围、验收条件、证据和退出条件；不设负责人或评审人。 |
| Stage brief | 阶段说明 / Stage brief | 只写范围、AC、依赖、退出条件，不复制行为需求。 |
| change map | 变更地图 | 包含多个 change 的 Stage 的并行计划：依赖、wave、目录与能力的主写 change、门记录、归档顺序；不是 OpenSpec artifact。 |
| wave | 波次 | 一批可以同时推进的 change。按依赖形状、环境可用性和合并冲突分批，并写明分批依据。 |
| depends_on | 前置依赖 | 允许开始前必须归档或所在 wave 已有门通过记录的前置 change；是使能条件，不是串行要求。 |
| Stage exit | 阶段退出 | 所有必需 change 归档、AC 有证据、报告完成、文档与状态真源一致后，由开发者本人在 E 门确认。 |
| change | 行为变更 | 一个可独立实现、验证和归档的行为增量。 |
| OpenSpec change | OpenSpec 变更 | 放在 `openspec/changes/<name>/` 下的变更包。 |
| capability spec | 能力规格 | 描述系统当前行为的长期规格，位于 `openspec/specs/`。 |
| capability owner | 能力归属 | 指拥有某个 capability 的**主写 change**，不是人；同一 capability 同一时刻只有一个，归档按顺序串行。 |
| spec delta | 规格增量 | change 中对能力规格的 `ADDED`/`MODIFIED`/`REMOVED` 变更。 |
| archive | 归档 | 把已完成的 change 合并进主规格并移入归档目录。 |
| traceability | 追溯矩阵 | 把 Stage AC 映射到 capability、requirement、scenario 和证据。 |
| Fast Track | 快速通道 | 不改变行为的小修，不经完整 change 流程。 |
| lane | 工作通道 | 判断当前工作走 Stage、change 还是 Fast Track。 |
| gate | 门禁 | 进入下一阶段前必须满足的检查条件。 |
| mechanical gate | 机械门 | 由 `scripts/governance/` 脚本判定并记录的检查；失败即失败，不靠人签字。wave 门和归档门都属于机械门。 |
| human gate | 人工门 | 需要人确认的检查。每个 Stage 只有两个：G0（开始）和 E（退出）。 |
| G0 | 开始确认 | Stage 开始时的一次人工确认：范围、非目标、AC 和适用的红线。 |
| E | 退出确认 | Stage 退出时的一次人工确认；任何人都不能替开发者宣布 Stage 退出。 |
| gate record | 门记录 | 某个 wave 门由脚本写入的日期、命令和 `pass`/`fail` 结果；没有记录即未通过，没有确认人。 |
| solo developer profile | 单人开发档位 | 默认档位：一个人独立开发，生成文档中不出现负责人、评审人、批准人或签署人。 |
| status source | 状态真源（status.json） | `docs/stages/<stage>/status.json`（schema `stage-status.v1`）是 Stage 状态的唯一存放处。 |
| generated status block | 生成状态块 | `generate_status_docs.py --sync` 注入到 `generated_targets` 文件中的状态块，位于 `<!-- BEGIN STATUS.GENERATED (<stage>) -->` 与 `<!-- END STATUS.GENERATED (<stage>) -->` 之间；不手改。 |
| evidence baseline | 证据基线 | `evidence_baseline.commit_sha` 加干净的工作区；不要求 `ci_run_id`。 |
| evidence | 证据 | 证明 AC 已满足的静态、单元、集成、真实数据或文档记录。 |
| AC | 验收条件 | 可编号、可验证的验收标准。 |
| L1 | 一级操作 | 开发/测试环境 + 合成数据 + 不触红线的操作，直接执行，不再询问。 |
| L2 | 二级操作 | 需要停下来确认的操作；所有红线都是 L2。 |
| red line | 红线（L2） | 永远判定为 L2 并停下来确认：生产/预生产、真实数据或真实凭据、对外暴露、关闭鉴权、`GRANT`/`REVOKE`、新建基础设施、不可逆操作。 |
| upstream contract freeze | 上游契约冻结单 | 记录上游契约现状的文档（`docs/workflow/templates/upstream-contract-freeze.md`）；契约状态为 `UNSPECIFIED` 时必须写明 `successor_change`。 |
| successor_change | 承接 change | 上游契约尚未确定时，承诺补齐该契约的后续 change；下游 Stage 不得要求上游 change 归档后才能开始。 |
| deletion surface / creation surface | 删除面 / 新建面 | 只做删除的改动与做新建的改动；两者不能放在同一个 change 里，纯删除 change 用 `*-cleanup` 命名。 |
