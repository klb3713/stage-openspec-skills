# Stage {{STAGE_NUMBER}} Brief：{{STAGE_TITLE}}

> 日期：{{DATE}}
> 设计依据：`docs/architecture.md`（draft）
> 首个变更：`openspec/changes/{{FIRST_CHANGE}}/proposal.md`
> 状态与门禁：`docs/stages/stage-{{STAGE_NUMBER}}/status.json`（唯一真源，本文件不重复写状态）

## 1. 目的

{{PURPOSE}}

## 2. 范围

### 2.1 本 Stage 交付

- {{DELIVERABLE_1}}
- {{DELIVERABLE_2}}

### 2.2 明确不交付

- {{NON_DELIVERY_1}}
- {{NON_DELIVERY_2}}

### 2.3 前置条件

| 条件 | 说明 | 未满足时 |
| --- | --- | --- |
| {{PRECONDITION_1}} | {{PRECONDITION_DETAIL_1}} | {{PRECONDITION_FALLBACK_1}} |
| {{PRECONDITION_2}} | {{PRECONDITION_DETAIL_2}} | {{PRECONDITION_FALLBACK_2}} |

### 2.4 上游契约

本 Stage 依赖的上游能力及其契约状态；`UNSPECIFIED` 必须写 `successor_change`，否则治理自检失败。下游不得以“上游 change 已归档”作为启动前置。

| 上游 capability | 契约状态 | successor_change | 说明 |
| --- | --- | --- | --- |
| `{{UPSTREAM_CAPABILITY_1}}` | {{UPSTREAM_STATUS_1}} | {{UPSTREAM_SUCCESSOR_1}} | {{UPSTREAM_NOTE_1}} |

契约冻结单模板：`docs/workflow/templates/upstream-contract-freeze.md`。

## 3. 领域与架构约束

- {{CONSTRAINT_1}}
- {{CONSTRAINT_2}}
- 不伪造认证、坐标、阈值、上游成功或真实数据证据。

## 4. 变更清单

> 依赖、波次、目录与 capability 归属、门禁和归档顺序见 `docs/stages/stage-{{STAGE_NUMBER}}-<slice>-change-map.md`；Stage 计划两个以上 change 时该文件必须存在。本表只记录范围，不记录状态：状态看 `docs/stages/stage-{{STAGE_NUMBER}}/status.json`。
>
> 删除面与新建面不写进同一个 change；只做删除的 change 单独命名为 `*-cleanup`。

| 变更 | 能力 | 说明 |
| --- | --- | --- |
| `{{FIRST_CHANGE}}` | `{{CAPABILITY_1}}` | {{CHANGE_DESCRIPTION_1}} |

## 5. 验收条件

| 编号 | 验收条件 | 主要证据 |
| --- | --- | --- |
| S{{STAGE_NUMBER}}-AC-01 | {{AC_1}} | {{EVIDENCE_1}} |
| S{{STAGE_NUMBER}}-AC-02 | {{AC_2}} | {{EVIDENCE_2}} |
| S{{STAGE_NUMBER}}-AC-03 | {{AC_3}} | {{EVIDENCE_3}} |

## 6. 安全、数据与证据

- {{SECURITY_DATA_1}}
- {{SECURITY_DATA_2}}
- 未签核规则/阈值只能输出技术结果，不能判定业务合格。

## 7. 退出条件

1. 所有必需 changes 已归档；
2. 所有 AC 有可复核证据；
3. `openspec validate --all --strict` 通过；
4. `python3 scripts/governance/run_all.py --stage stage-{{STAGE_NUMBER}} --gate E` 治理自检 0 errors；
5. Stage 报告记录环境、命令、偏差、遗留；
6. 文档同步完成（`status.json` 已 `--sync`，状态块与真源一致）；
7. 本人确认退出（单人档位不设评审人或签字人）。

退出由本人确认，不由脚本自动宣布；change 归档不等于 Stage 退出。

## 8. 开放决策

> 本表只列未决问题；已决决策、转出项和偏差记在 `docs/stages/stage-{{STAGE_NUMBER}}/status.json`。不要求负责人、期限或到期动作。

| 编号 | 问题 | 影响 | 处理 |
| --- | --- | --- | --- |
| S{{STAGE_NUMBER}}-D1 | {{OPEN_DECISION_1}} | {{DECISION_IMPACT_1}} | {{DECISION_HANDLING_1}} |

## 9. 参考

- `docs/architecture.md`
- `docs/workflow/RUNBOOK.md`
- `docs/stages/stage-{{STAGE_NUMBER}}/status.json`
- `openspec/changes/{{FIRST_CHANGE}}/proposal.md`
