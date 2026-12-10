# 档位（profiles）

档位只决定初始化时生成多少治理文件。两者都按单人开发运作：不要求负责人、评审人、签字人、期限、SLA 到期动作、在途上限（WIP）、CI run id 或开发环境授权信封。

## lite（默认）

适用：任何仓库。治理只包含每次改动都会用到的东西。

| 路径 | 来源 | 说明 |
| --- | --- | --- |
| `openspec/config.yaml` | `assets/openspec.config.yaml` | schema、上下文、artifact 规则、apply/archive 指引 |
| `AGENTS.md` | `assets/AGENTS.template.md` | 真源、车道、硬约束、安全、禁止 |
| `CLAUDE.md` | 指向 `AGENTS.md` 的相对软链接 | 软链接失败时用 `assets/CLAUDE.template.md` |
| `docs/workflow/RUNBOOK.md` | `assets/RUNBOOK.template.md` | 车道、懒加载触发条件、确认点、生命周期、命令 |
| `docs/workflow/templates/stage-brief.md` | `assets/stage-brief.template.md` | 触发条件出现时才用 |
| `docs/workflow/templates/change-map.md` | `assets/change-map.template.md` | 触发条件出现时才用 |
| `scripts/governance/check_env_level.py` + `README.md` | `assets/governance/` | 环境判级 |

不生成：Stage 文档、阶段状态文件、生成的状态块、追溯矩阵、门禁运行器；第一个 change 只在用户点名第一个切片并要求时才建。

## heavy

适用：安全/合规、生产基础设施，或用户明确要求 Stage 层。

在 lite 之上增加：

- `docs/architecture.md` 草案：记录访谈得到的组件与约束，未知项写开放问题；
- 第一个切片的 Stage brief（一页）：含环境/数据边界表，AC 表写明证据层（静态/契约、单元、集成、真实数据、文档）；
- 迷你 change map：仅在两个在途 change 写同一目录或 capability、或要并行时；
- 校验时跑 `python3 scripts/governance/check_env_level.py --self-test`，结果写进交接。

仍然不生成：阶段状态文件、生成的状态块、追溯矩阵、门禁运行器。

## 选档

默认 lite。Stage 文档懒加载：触发条件出现时再补一页 brief，没有返工成本；一开始就生成全套文档，成本立刻发生。

| 触发 | 动作 |
| --- | --- |
| 一次交付需要 ≥2 个 change | 建 Stage brief |
| 跨域/跨能力，或新增安全、数据、公共 API 边界 | 建 Stage brief |
| 跨会话或跨周 | 建 Stage brief |
| 两个在途 change 写同一目录或 capability、要并行、一个等另一个 | 建迷你 change map |

## 目录约定

```
AGENTS.md
CLAUDE.md -> AGENTS.md
docs/
├── architecture.md            # 按需
├── workflow/
│   ├── RUNBOOK.md
│   └── templates/
│       ├── stage-brief.md
│       └── change-map.md
└── stages/                    # 按需，懒加载
    └── stage-1-<slice>-brief.md
openspec/
├── config.yaml
├── specs/
└── changes/
scripts/governance/
├── README.md
└── check_env_level.py
```
