# 中文术语表

本表只统一本仓库文档和对话中的中文译法，不改变规则。规则以英文 `SKILL.md`、项目内的 `AGENTS.md` 和 OpenSpec 规格为准。

| English | 建议中文 | 说明 |
|---|---|---|
| Stage-lite | 阶段 / 交付阶段 | 一次较大的交付程序：范围、变更清单、验收条件、退出条件。懒加载，只有触发条件成立才建；单个 change 不建 Stage。 |
| lazy trigger | 懒加载触发条件 | 决定是否建 Stage 文档的条件。brief：一次交付需要 ≥2 个 change、跨域或跨能力、新增安全/数据/公共 API 边界、跨会话或跨周、用户要求。迷你 change map：两个在途 change 写同一目录或 capability、要并行、一个必须等另一个。 |
| Stage brief | 阶段说明 / Stage brief | 一页纸：目的、范围、变更清单、验收条件表（编号 | 验收条件 | 承载 change | 证据）、开放决策、退出条件、确认记录；不复制行为需求。 |
| change map | 迷你变更地图 | 只在 change 有重叠或并行时建：依赖、负责目录、归档顺序、共享文件的主写 change；没有波次，也没有逐 change 的门记录；不是 OpenSpec artifact。 |
| depends_on | 前置依赖 | 允许开始前必须先完成的前置 change；是使能条件，不是串行要求。 |
| Stage exit | 阶段退出 | 所有必需 change 已归档、每条 AC 有证据或标记 `not passed`、开发者本人在 E 确认后退出；归档 change 不等于交付退出。 |
| change | 行为变更 | 一个可独立实现、验证和归档的行为增量。 |
| light-change | 轻量变更 | 改行为的默认车道：一个 OpenSpec change，`proposal.md` + delta spec（或 `skip_specs: true`）+ `tasks.md`，`design.md` 按需；不建 Stage。 |
| OpenSpec change | OpenSpec 变更 | 放在 `openspec/changes/<name>/` 下的变更包。 |
| change naming | change 命名 | 能力/行为 change 用 `<领域>-<对象>`；不产生 capability 的支撑 change 用 `<领域>-<用途>`；只做删除的 change 用 `<领域>-<对象>-cleanup`。已存在的目录不重命名。 |
| capability spec | 能力规格 | 描述系统当前行为的长期规格，位于 `openspec/specs/`。 |
| capability owner | 能力归属 | 指拥有某个 capability 的**主写 change**，不是人；写同一 capability 的 change 串行归档，两次归档之间跑 `openspec validate <change-name> --strict`。 |
| spec delta | 规格增量 | change 中对能力规格的 `ADDED`/`MODIFIED`/`REMOVED` 变更。 |
| archive | 归档 | 把已完成的 change 合并进主规格并移入归档目录。 |
| Fast Track | 快速通道 | 行为不变的小修：普通提交加验证，不建 change。 |
| lane | 工作通道 | Fast Track / light-change / Stage-lite 三条车道，选能用的最轻一条。 |
| gate | 门禁 | 进入下一步前必须满足的检查条件。现在只有两类：按风险触发的人工确认点，以及归档前的机械检查（task 完成或明确延后、`openspec validate <change-name> --strict` 通过）；`--all --strict` 留给交付退出（E）与定期全量体检。 |
| confirmation | 确认点 | 按风险触发，不按车道触发：红线每次都停；已确认的范围、AC 或车道变化要重新确认；Stage-lite 的 G0 与 E；归档前问一次（用户已说“实现并归档”则不问）。 |
| G0 | 开始确认 | Stage-lite 开始时的人工确认：范围、非目标、AC 和适用的红线；只有存在 brief 时才有 G0。 |
| E | 退出确认 | Stage-lite 退出时的人工确认；任何人都不能替开发者宣布交付退出。 |
| mechanical classification | 机械分级 | 由 `scripts/governance/check_env_level.py` 判定 L1/L2。仓库没有状态生成器、状态校验器或门禁运行器。 |
| solo developer profile | 单人开发档位 | 默认姿态：一个人独立开发，生成文档中不出现负责人、评审人、批准人或签署人。 |
| profile | 档位 | `lite`（默认）/ `heavy`（安全合规、生产基础设施，或明确要求 Stage 层）。只决定生成多少治理文件，不决定团队规模。 |
| status | 状态 | change 的状态是 OpenSpec 的 task 勾选与 `openspec status --change <name>`；交付的状态是 brief 的变更清单、AC 表和确认记录。没有阶段状态文件、生成状态块、追溯矩阵或门禁运行器。 |
| evidence | 证据 | 证明 AC 已满足的静态、单元、集成、真实数据或文档记录，以真实命令输出为准，写在 brief 的 AC 表里。默认不为每个 change 建 `evidence/` 目录，真实数据 AC 需要时除外。 |
| AC | 验收条件 | 可编号、可验证的验收标准。 |
| L1 | 一级操作 | 开发/测试环境 + 合成数据 + 不触红线的操作，直接执行，不再询问。 |
| L2 | 二级操作 | 需要停下来确认的操作；所有红线都是 L2。 |
| red line | 红线（L2） | 永远判定为 L2 并停下来确认：生产/预生产、真实数据或真实凭据、对外暴露、关闭鉴权、`GRANT`/`REVOKE`、新建基础设施、不可逆操作。 |
| deletion surface / creation surface | 删除面 / 新建面 | 只做删除的改动与做新建的改动；两者不能放在同一个 change 里，纯删除 change 用 `*-cleanup` 命名。 |
