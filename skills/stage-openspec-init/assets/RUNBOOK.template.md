# {{PROJECT_NAME}} 工作流 RUNBOOK

> 状态：draft。本人确认一次即生效；单人开发档位不设负责人、评审人或签字人。
> 本文件说明 Stage 与 OpenSpec 怎么配合；规则真源是 `AGENTS.md` 和 `openspec/config.yaml`。
> 最后更新：{{DATE}}

## 1. 文档职责

职责划分与真源表见 `AGENTS.md` §1。本文件只写操作步骤、门禁与常见错误；一份事实只维护一个地方，其他文档用链接引用。阶段状态只维护在 `docs/stages/<stage>/status.json`（见 §10）。

## 2. 两级模型

```text
Stage（治理单元）
├── change A（行为单元） → archive → openspec/specs/
├── change B（行为单元）
└── Stage 报告 / AC 证据 / 文档同步 / 本人确认（退出）
```

- **Stage**：一段时间内的交付范围、授权、跨域协调、资源/环境准入、AC、证据和退出。
- **change**：一次可观察行为变化；归档后更新主规格。
- **Fast Track**：行为不变的小修；不建 change。

两级门禁不能合并：

1. change archive：tasks 完成、证据可复核、traceability 一致、validate 通过。
2. Stage exit：所有必需 changes 归档、Stage AC 有证据、报告完成、文档同步、本人确认。

人工确认每个 Stage 只有两次：开始（G0）与退出（E）。其余门是**机械门**：脚本判定，结论写进 `status.json`，没有记录就是没通过。

一个 Stage 有两个以上 change 时，change map 决定“什么时候做、能并行到什么程度”：

- 依赖边只表示可以开始；wave 是人工分批，分批依据（环境、合并冲突、是否需要串行联调）写在 map 里；
- 每个 wave 有一道门；门在 `status.json` 的 `gates` 有 pass 记录才算通过；
- 共享目录、共享清单和 capability 各有唯一**主写 change**（不是人），其他 change 只提补丁；
- 归档顺序由 map 决定，同一 capability 串行归档。

## 3. 流程档位

| 档位 | 适用 | 最小治理 |
| --- | --- | --- |
| 轻 | 原型、内部工具 | `AGENTS.md` + `openspec/config.yaml` + change + 机械判级脚本；不建 Stage |
| 中（默认） | 需要 Stage 层的产品 | 轻 + Stage 0 基线 + 当前 Stage brief + traceability + `status.json` + 全部治理脚本 |
| 重 | 安全/合规、生产基础设施 | 中 + 更严格的证据分层、环境/数据授权表、报告路径 |

默认中档。不要一开始复制大型项目的全部 Stage。

**单人开发档位（solo）是默认运作方式**，三档都不要求：

- 负责人、评审人、签字人或审批记录；
- 期限、SLA 到期动作、在途上限（WIP）；
- CI run id、开发环境授权信封。

仍然硬性保留：红线永远 L2 并逐次确认（§7.1）、判级由脚本机械执行、状态单一真源（§10）、证据基线 commit + 干净工作树、不自动批准/归档/commit/宣布退出、不为通过门禁删断言或扩大 skip、删除面与新建面不同 change、上游契约 `UNSPECIFIED` 必须有 `successor_change`、下游不得以“上游 change 已归档”为启动前置。

## 4. Stage 生命周期

`draft → approved → in_progress → partial → exited`

- **draft**：范围/AC 可讨论，不能据此实施。
- **approved**：本人确认范围、AC、非目标、资源和退出条件。
- **in_progress**：按 change 推进；未完成项保留。
- **partial**：部分交付，必须写清未完成项和影响。
- **exited**：退出条件有证据满足；不是“目录存在”或“代码写完”。

状态只写在 `docs/stages/<stage>/status.json` 的 `state` 字段；改完状态后运行 `--sync` 重新生成文档里的状态块（§10、§11）。不在 brief、README 或报告里另写一份状态。

Stage brief 必须写：

- 目的、交付、明确不交付；
- 前置条件和未满足时的处理；
- 上游契约及其状态（`UNSPECIFIED` 时写 `successor_change`）；
- 可编号 AC（如 `S1-AC-01`）；
- change 清单（依赖、wave 与归属见 change map）；
- 安全/数据/证据要求；
- 退出条件和开放决策。

Stage brief 不写行为细节；行为放 change 的 delta specs。

## 5. OpenSpec change 生命周期

1. **分类**：行为变化走 change；行为不变走 Fast Track；新模块/跨域/新边界走 Stage。
2. **命名**：OpenSpec 不校验 change 目录名，创建前先按约定命名：

   | 类型 | 目录名 | 例子 |
   | --- | --- | --- |
   | 能力/行为 change | `<领域>-<对象>`，kebab-case，**不带 Stage 前缀** | `quality-item-catalog`、`remote-quality-execution` |
   | 只属于某个 Stage、不产生 capability 的支撑 change（环境、工具、纯治理） | `stage-<n>-<用途>` | `stage-1-dev-environment` |
   | 只做删除的 change | `<领域>-<对象>-cleanup` | `legacy-import-cleanup` |

   名字描述行为边界，不写类名、文件路径、AC 编号；Stage 归属写在 Stage brief 变更清单、traceability 和路线图里，不编码进目录名，否则跨 Stage 修复后名字会说谎。change 名与 capability 名可以相同或不同，但要在 `proposal.md`/`traceability.md` 说明映射。已存在的 change 不为了统一而重命名，会断掉引用；新约定只用于新建 change。删除面与新建面不写进同一个 change。

3. **创建**：

```bash
openspec new change <change-name>
openspec instructions proposal --change <change-name>
openspec instructions specs --change <change-name>
openspec instructions design --change <change-name>
openspec instructions tasks --change <change-name>
```

4. **写 artifacts**：

- `proposal.md`：为什么现在做、改什么、不做什么、capabilities、影响；
- `specs/<capability>/spec.md`：ADDED/MODIFIED/REMOVED Requirements；每条 requirement 至少一个 WHEN/THEN scenario；
- `design.md`：只在有跨切面/数据/接口/迁移决策时写；
- `tasks.md`：可独立验证的任务，每条写验证方式；不写负责人、期限或 SLA；
- `traceability.md`：Stage AC → requirement/scenario → 计划证据。

5. **确认**：本人确认后才能实施；“artifacts 存在”不是实施授权，也不需要评审人或签字。
6. **实施**：按 tasks 依赖顺序，并遵守 change map 的 wave 门；上一 wave 的门在 `status.json` 没有 pass 记录时不开始下一批。只有验证通过才勾选 task。
7. **归档**：

```bash
openspec validate --all --strict
openspec status --change <change-name>
python3 scripts/governance/run_all.py --stage <stage>
openspec archive <change-name>
```

归档前确认 tasks、证据、traceability、真实/合成数据边界；归档后更新 `status.json` 的 `changes`、对应 gate 和 `evidence_baseline.commit_sha`，再 `--sync`。归档不等于 Stage 退出。

## 6. AC 追溯

- Stage AC 编号只在本 Stage 使用，不写进长期 capability 名称。
- 每条 AC 至少映射到一个 requirement/scenario，或明确标记“未覆盖/延后”。
- 证据分层：静态/契约、单元、集成、真实数据、文档。
- 没有证据的 AC 只能标 `planned` 或 `not passed`，不能标 `verified`。
- 归档时 traceability 必须能回答：哪条 AC、哪个行为、哪次验证、什么环境。

## 7. 安全与数据门禁

认证/授权、真实数据、秘密、未签核阈值与生产操作的硬约束见 `AGENTS.md` §7，这里不重复。证据分层与“无证据不得标 verified”见本文件 §6。

### 7.1 服务启停分级（唯一真源）

先判级再执行；命中红线即停，禁止“先启动后补确认”。判级由脚本机械执行，不靠记忆：

```bash
python3 scripts/governance/check_env_level.py --help   # 查看参数
python3 scripts/governance/check_env_level.py --command "<命令>" --env dev --target local --data synthetic
```

| 级别 | 适用 | 前置条件 | 确认与事后 |
| --- | --- | --- | --- |
| L1 直接执行 | 本地进程/容器，dev/test 环境，合成数据，无真实凭据，不对外暴露，未命中任何红线 | 只绑 localhost；合成数据；用完即拆；不得作为真实数据验收证据 | 无需确认；需要留痕时把命令、时间、退出码记在 task 备注或 change 的 `evidence/` |
| L2 逐次确认 | 生产/预发、真实数据或真实凭据、权限或基础设施变更、不可逆操作、公网暴露、关闭鉴权、`GRANT`/`REVOKE` | 先停止并说明目的/环境/数据/影响面 | 每次重新请求确认；按批准范围执行；证据落 change 的 `evidence/` |

红线清单（命中任意一条即 L2）：生产或预发环境、真实数据或真实凭据、公网暴露、关闭鉴权、`GRANT`/`REVOKE`、新基础设施、不可逆操作。

判定顺序：先查红线，命中即停并确认；未命中且环境为 dev/test、数据为合成即 L1。§8 的命令清单只表示命令形态，**不等于自动 L1**。分级只放宽本地启停，不放宽 change 实施授权、归档、Stage 退出或真实数据验收。

## 8. 常用命令

工具链：OpenSpec 2.1.0、Node.js >=22.20.0；项目内安装时，下面所有 OpenSpec 命令前加 `npx` 或 `pnpm exec`。治理脚本需要 Python 3.9+，只用标准库。

```bash
# 安装/同步依赖
{{INSTALL_CMD}}

# 开发
{{DEV_CMD}}

# 测试
{{TEST_CMD}}

# 静态检查/格式
{{LINT_CMD}}

# 构建
{{BUILD_CMD}}

# OpenSpec
openspec list
openspec list --specs
openspec validate --all --strict
openspec status --change <change-name>

# 治理（一条命令）
python3 scripts/governance/run_all.py --stage <stage>
python3 scripts/governance/run_all.py --stage <stage> --gate <gate-id>
```

## 9. 常见错误

| 错误 | 后果 | 正确做法 |
| --- | --- | --- |
| 把 Stage brief 写成行为规格 | 与 capability spec 双真源 | Stage 只写范围/AC/退出；行为放 change |
| 用 `openspec archive` 代替 Stage 退出 | 把变更完成误读为阶段验收 | 两级门禁分开 |
| 用 `openspec status` 判断已确认 | 未确认的变更被当成批准 | 确认记录放 Stage 报告或 `status.json` |
| 复制旧模板或旧脚本 | 产生第二套流程 | 用 `openspec new change` + `instructions` |
| 一个 change 塞整个 Stage | 无法独立验证/归档 | 按行为边界拆 change |
| 把拓扑层当 wave | 并行度与真实约束不符，关键路径失控 | wave 由人按环境/冲突分批，并写分批依据 |
| 并行 change 各自改 lockfile/聚合配置 | 合并冲突，构建长期红 | 共享清单由 change map 指定主写 change 在门内统一更新 |
| 跳过 wave 门直接开下一个 change | 下游基于未稳定接口返工 | `status.json` 没有 pass 记录就不开始下一批 |
| 在 brief/README 里另写一份阶段状态 | 两份状态互相漂移 | 状态只写 `status.json`，文档状态块用 `--sync` 生成 |
| 手改状态块 | 与真源不一致，`--check-docs` 失败 | 改 `status.json` 后重新 `--sync` |
| 为了让门通过删断言或扩大 skip | 门形同虚设 | 修实现或修规格，不改判定 |
| 用合成数据证明真实数据 | 证据造假 | 合成夹具只做自动化；真实验收另记 |
| 未签核阈值直接判定合格 | 业务结论无依据 | 只输出技术结果或 `NOT_EVALUATED` |
| 为了本地演示关闭鉴权 | 安全边界失效 | 用受控测试上下文，不对外暴露 |

## 10. 状态真源与证据基线

`docs/stages/<stage>/status.json`（schema `stage-status.v1`）是阶段状态的唯一真源，内容包括：

- `state` 与生命周期状态；
- `gates`：每道门的 id、类型（machine/human）、结论与证据位置；
- `upstream_contracts`：上游 capability 的契约状态，`UNSPECIFIED` 必须带 `successor_change`；
- `changes`：本 Stage 的 change 及其归档状态；
- `deviations`：偏差、影响与补救；
- `deferred`：延后项，必须写 `successor_change`；
- `decisions`：已决决策与理由；
- `evidence_baseline`：`commit_sha` 与 `clean_tree`；
- `generated_targets`：需要注入状态块的文档。

文档里的状态块由脚本生成，标记为 `<!-- BEGIN STATUS.GENERATED (<stage>) -->` … `<!-- END STATUS.GENERATED (<stage>) -->`，**不手写**。

证据基线要求：

- `evidence_baseline.commit_sha` 指向产生当前证据的提交；
- 工作树干净（`git status --porcelain` 为空）；
- 不要求 `ci_run_id`；没有 CI 就不写。

## 11. 治理脚本（一条命令）

```bash
python3 scripts/governance/run_all.py --stage <stage> [--gate <gate-id>] [--strict]
```

它依次执行：机械判级自测、状态真源自测、状态真源校验（可带 `--gate`）、生成并同步状态文档、文档一致性复检。

- 工具自检失败是硬失败；
- 仓库现状的发现默认只报告；`--strict` 或 `CI=true` 时升格为失败；
- 常用单项命令见 `scripts/governance/README.md`。
