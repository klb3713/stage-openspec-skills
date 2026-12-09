# 上游契约冻结单（Stage 准入门）

> 用途：Stage 进入 `approved` 前确认下列契约已冻结。任一项 `UNSPECIFIED` 的能力**不得写进本 Stage 的 AC**，只能列为非目标 + 承接 change。
> 本单是计划件，不是实现验收证据。
> 单人开发档位下不设负责人、评审人或签字人；确认即本人确认。
> 冻结单确认日期：{{DATE}}

## 1. 冻结项

| 字段 | 要求 | 状态 | 证据 / 承接 |
| --- | --- | --- | --- |
| 能力名与边界 | 明确上游 capability / 接口名与职责边界 | FROZEN \| UNSPECIFIED | {{EVIDENCE_1}} |
| 请求与响应字段 | 字段名、类型、可空性、单位、枚举 | FROZEN \| UNSPECIFIED | {{EVIDENCE_2}} |
| 路径与地址 | 路径、命名空间、目标实例来源 | FROZEN \| UNSPECIFIED | {{EVIDENCE_3}} |
| 关键语义 | 计数、状态、去重、分页等业务语义的确切定义 | FROZEN \| UNSPECIFIED | {{EVIDENCE_4}} |
| 规模与限制 | 上限、分片、超限行为 | FROZEN \| UNSPECIFIED | {{EVIDENCE_5}} |
| 错误分支 | 失败、跳过、未授权、超时、半写、重复投递 | FROZEN \| UNSPECIFIED | {{EVIDENCE_6}} |
| 权限与鉴权 | 该能力的鉴权与授权模型 | FROZEN \| UNSPECIFIED | {{EVIDENCE_7}} |
| 排期 | 上游交付窗口与本 Stage 的依赖窗口 | FROZEN \| UNSPECIFIED | {{EVIDENCE_8}} |

## 2. 未冻结项处置

1. 在 `docs/stages/<stage>/status.json` 的 `upstream_contracts` 标 `UNSPECIFIED` 并填 `successor_change`（缺 `successor_change` 时治理自检失败）。
2. 写进 brief 的「明确不交付」，不写成 AC，不作为 wave 门或 Stage 退出前置。
3. 建承接 change，并在 `status.json` 的 `decisions` 登记问题与承接 change。
4. 契约冻结后走新 change，不回头补写已归档 artifacts。
5. 下游 Stage 不得以“上游 change 已归档”作为启动前置。

## 3. 开放决策

开放决策记在 `status.json` 的 `decisions`（id / question / status / successor_change），必要时另写 `docs/stages/<stage>/decision-log.md`；不设负责人、期限或到期默认动作，按实际进展处置。
