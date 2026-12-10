# Stage + OpenSpec Skills

三个 repo-local skill，帮助 coding agent 走**能用的最轻车道**：

- **Fast Track**：行为不变，普通提交加验证；
- **light-change**：改行为的默认车道，一个 OpenSpec change：`proposal.md`、delta spec（或 `skip_specs: true`）、`tasks.md`，`design.md` 按需；
- **Stage-lite**：一页 brief，只在一次交付需要 ≥2 个 change、跨边界或跨会话时才建。

单个 change 不建 Stage。它们只是操作说明，不是框架，不引入运行时依赖、服务或第二套真源。生成到仓库里的文件才是规则；skill 只帮助 agent 按规则执行。

[English README](README.md)

## 为什么需要

只做“写个规格”的流程通常有两种失败：

1. 每个功能都变成孤立的小 change，没人对更大的交付和证据负责；
2. 整个交付变成一个巨型 change，主规格直到最后才更新。

这个项目把两件事分开，同时让第二件保持便宜：

| 层 | 回答的问题 | 产物 |
|---|---|---|
| Stage-lite（懒加载） | 交付什么、退出前必须成立什么、有什么证据？ | 一页 `docs/stages/stage-N-*-brief.md` |
| OpenSpec change | 哪个行为变了、怎么验证？ | `openspec/changes/<change>/` |
| Capability spec | 现在什么是真的？ | `openspec/specs/<capability>/spec.md` |

一次 Stage-lite 交付可以包含多个 change；触发条件不成立时，change 独立存在。**change archive 不等于交付退出。**

change 有重叠或要并行时，Stage-lite 还会维护一份迷你 change map（`docs/stages/stage-N-*-change-map.md`）：`depends_on`、每个目录与能力由哪个 change 主写、归档顺序、共享文件的主写 change、并行提示。change map 里的“owner”一律指**拥有某个路径或能力的 change（主写 change）**，永远不是人。OpenSpec 没有跨 change 依赖模型，所以 map 只是仓库自己的计划文档，不是 OpenSpec artifact，也不复制行为需求。

## 车道

| 车道 | 适用 | 产物 | 停点 |
|---|---|---|---|
| Fast Track | 行为不变：风格、文档、配置、行为等价的 bug 修复 | 普通提交 + 验证 | 无 |
| light-change（改行为的默认） | 一个能力、一个行为边界，没有重叠的在途 change，没有新的安全/数据边界 | `proposal.md` + delta spec（或 `skip_specs: true`）+ `tasks.md`；`design.md` 按需 | 归档前确认一次 |
| Stage-lite | 一次交付需要 ≥2 个 change、跨域或跨能力、新增安全/数据/公共 API 边界、跨会话 | 一页 Stage brief + 每个 change 用 light 产物；迷你 change map 仅在重叠或并行时 | G0（brief）与 E（退出） |

先轻后重没有代价，先重后轻要返工。

**懒加载触发条件。** 至少满足一条才建 brief：一次交付需要 ≥2 个 change；跨域或跨能力，或新增安全、数据、公共 API 边界；跨会话或跨周；用户要求建 Stage。至少满足一条才建迷你 change map：两个在途 change 写同一目录或同一 capability；change 要并行执行；一个 change 必须等另一个。没有 map 时的默认规则：写同一 capability 的 change 串行归档，两次归档之间跑 `openspec validate <change-name> --strict`。

**change 目录命名。** 能力/行为 change 用 `<领域>-<对象>`；不产生 capability 的支撑 change 用 `<领域>-<用途>`；只做删除的 change 用 `<领域>-<对象>-cleanup`，并与新建 change 分开。已存在的 change 目录不为了统一而重命名。

## 治理模型：单人开发档位

默认是**单人开发档位**：一个开发者独立工作，生成的文档里不出现任何负责人、评审人、批准人或签署人。

**机械执行的部分**

- **机械分级。** `python3 scripts/governance/check_env_level.py` 根据命令、环境、目标对象和数据判定操作级别。开发/测试环境 + 合成数据 + 不触红线 = **L1**，直接执行，不再询问。

**停下来确认的部分——按风险触发，不按车道触发**

| 触发 | 怎么做 |
|---|---|
| 红线：生产/预发、真实数据或凭据、公网暴露、关闭鉴权、`GRANT`/`REVOKE`、新基础设施、不可逆 | 每次都停；先用 `check_env_level.py` 判级，脚本不构成授权 |
| 已确认的范围、AC 或车道发生变化 | 停下重新确认 |
| Stage-lite 开始（G0） | 给出 brief，等确认 |
| Stage-lite 退出（E） | 给出带证据的 AC 表，等确认 |
| 归档 | 归档前问一次；用户已说“实现并归档”则不问 |

用户请求本身要求实现时就是计划确认（“实现 X”“修 Y”）。只要求规划、调查或评审时不是：产物存在不等于实施授权。

**永远不做**

- 不自动批准设计、不自动 archive change、不自动 commit、不自动宣布交付退出。
- 不为了让检查通过而删除断言或放宽 skip。
- 不创建 `openspec/templates/`，不使用本地 OpenSpec 包装脚本。

**change 形态规则**

- 只做删除的 change 和做新建的 change 不能放在同一个 change 里（`*-cleanup`）。
- 上游契约未定时写进 brief 的开放决策并指定承接 change；下游交付不要求上游 change 归档后才能开始。

**没有状态层。** 仓库不维护阶段状态文件、生成的状态块、追溯矩阵或门禁运行器。change 的完成度就是 OpenSpec 的 task 勾选与 `openspec status --change <name>`；交付的验收证据写在 brief 的 AC 表里（编号 | 验收条件 | 承载 change | 证据）。唯一的治理脚本是 `skills/stage-openspec-init/assets/governance/check_env_level.py` 及其 `README.md`，复制到目标仓库的 `scripts/governance/`。

**迁移旧治理层。** 仍然带着 `docs/stages/<stage>/status.json`、`<!-- BEGIN STATUS.GENERATED … -->` 状态块、追溯矩阵、波次门、每个 change 的 `evidence/` 目录或旧状态/门禁脚本的仓库，用 [`stage-project-bootstrap`](skills/stage-project-bootstrap/SKILL.md) 的“Migrating an older governance layer”一节迁移；每次删除前先给 diff 并取得确认。

## 包含的 skill

| Skill | 用途 | 不会做 |
|---|---|---|
| [`stage-openspec-init`](skills/stage-openspec-init/SKILL.md) | 为新仓库/治理不完整仓库建立最小 Stage + OpenSpec 骨架；检测并引导安装 OpenSpec | 写业务代码、批准 Stage、自动 archive 或 commit |
| [`stage-project-bootstrap`](skills/stage-project-bootstrap/SKILL.md) | 审计并最小修复已有治理层的文档/命令漂移；把旧的状态文件与波次门迁移成懒加载模型 | 新建治理层、批量建 Stage、实现功能 |
| [`stage-change-workflow`](skills/stage-change-workflow/SKILL.md) | 选最轻车道；只生成该车道的产物；在按风险触发的确认点停下 | 自动批准、自动归档、自动宣布交付退出、伪造证据 |

`stage-openspec-init` 是入口，另外两个负责日常操作和修复/迁移。

## 要求

- **Node.js >= 22.20.0**（OpenSpec CLI 的 engine 要求）。
- **OpenSpec 2.1.0**（安装时的固定版本，见 [`references/toolchain.md`](skills/stage-openspec-init/references/toolchain.md)）。skill 使用 `openspec new change`、`openspec instructions`、归档时的 `openspec validate <change-name> --strict`、Stage-lite 退出时的 `openspec validate --all --strict`、`openspec status --change`、`openspec archive`。
- **git**。skill 会读 `git status`，不自动提交。
- **Python 3**（只用标准库），用于生成的 `scripts/governance/check_env_level.py`。
- 能读文件并运行 shell 的 agent（Claude Code、Codex 或其他 coding agent）。

版本策略：缺少 `openspec` 时停下并指向 `references/toolchain.md`；版本不是 2.1.0 时报告实际版本，只要命令行为与文档一致就继续，只有命令输出与流程矛盾时才停。skill 不安装也不升级任何东西。

init skill 会先检测工具链。缺少 OpenSpec 时给出精确安装命令并等待确认；不会静默安装、升级，也不会用 `sudo`/`latest`。

## 语言策略

skill 用英文编写，英文是唯一权威指令，不维护第二份全文翻译，避免规则漂移。

- **回复跟随用户。** 中文请求用中文回复。
- **生成文档跟随项目。** `stage-openspec-init` 按项目主语言生成 `AGENTS.md`、`RUNBOOK.md`、Stage brief 和 change 正文；中文项目通常使用中文。
- **OpenSpec 结构保持英文。** `## ADDED Requirements`、`SHALL`/`MUST`、CLI 命令、文件路径和代码标识符不翻译。
- **已加入中文触发词。** 每个 skill 的 `description` 末尾都有中文触发语，例如“建立 Stage/OpenSpec 治理”“准备归档”，中文请求不需要全文翻译也能正确路由。

术语统一见 [中文术语表](docs/GLOSSARY.zh-CN.md)。

## 安装

这些 skill 是 **repo-local** 的，没有全局安装包。

### Claude Code

```bash
git clone https://github.com/klb3713/stage-openspec-skills.git
cd /path/to/your-project
mkdir -p .claude/skills
cp -R /path/to/stage-openspec-skills/skills/* .claude/skills/
```

Claude Code 会自动发现 `.claude/skills/<name>/SKILL.md`。如果希望跟随上游更新，也可以对每个 skill 建 symlink。

### Codex / 其他 agent

没有统一的 skill 安装器。克隆仓库后任选一种：

- 让 agent 直接读 `skills/<name>/SKILL.md` 及其引用的文件；
- 把 skill 目录复制到 agent 的项目级技能目录；
- 在项目 `AGENTS.md` 加一行：

```text
Stage/OpenSpec 相关任务先读 skills/stage-openspec-init/SKILL.md 及其 references/assets。
```

不要只复制 `SKILL.md`：`stage-openspec-init` 还需要 `assets/` 和 `references/`。

### 验证

在本仓库运行：

```bash
node scripts/check-skills.mjs
```

在目标项目中，确认工具链可用后运行：

```bash
openspec --version   # 安装固定 2.1.0；其他版本如实报告
openspec doctor
```

## 快速开始

### 新仓库

```text
使用 stage-openspec-init 为这个仓库建立治理。
模式：new；档位：lite。
先做只读体检，然后给我：
- 要创建的文件，
- 占位符和开放决策，
- 工具链方案，
- 验证命令。
我确认前不要写文件。
```

确认后，skill 生成最小治理骨架；Stage 文档只在触发条件成立时生成，第一个 OpenSpec change 只在你点名第一个切片并要求时才建，并在实施前停下。默认是单人开发档位；`档位：` 只决定生成多少治理文件。

之后用日常流程：

```text
使用 stage-change-workflow 判断并规划下一个切片。
先读 AGENTS.md、RUNBOOK 和 OpenSpec specs。
我批准计划前不要写代码。
```

日常没有状态命令：进度看 OpenSpec 的 task 勾选与 `openspec status --change <name>`，交付证据写在 brief 的 AC 表里。

### 已有仓库

```text
使用 stage-project-bootstrap 审计这个仓库的 Stage/OpenSpec 治理。
用表格报告：area | finding | severity | proposed action。
不要创建缺失的治理文件；治理层不存在时交给 stage-openspec-init。
不要重写历史或批量建 Stage。
```

审计发现状态文件、生成的状态块、追溯矩阵、波次门或旧的状态/门禁脚本时，同一个 skill 负责迁移到懒加载 Stage-lite 模型，每次删除前先给 diff。

## `stage-openspec-init` 生成什么

`lite` 档位（默认）：

```text
AGENTS.md
CLAUDE.md                              # 指向 AGENTS.md 的相对软链接
README.md                              # 只加一段工作流入口
docs/workflow/RUNBOOK.md
docs/workflow/templates/stage-brief.md
docs/workflow/templates/change-map.md
scripts/governance/
  check_env_level.py
  README.md
openspec/config.yaml
```

其余全部懒加载：

- `docs/stages/stage-1-<slice>-brief.md`：第一个切片触发 Stage-lite 条件时才建；
- `docs/stages/stage-1-<slice>-change-map.md`：两个在途 change 写同一目录或 capability、要并行、或一个必须等另一个时才建；
- `docs/architecture.md`：明确标注为草案，只在访谈得到值得记录的组件与约束时才写；
- `openspec/changes/<first-change>/`（`proposal.md`、`specs/<capability>/spec.md`、`tasks.md`，`design.md` 按需）：用户点名第一个切片并要求时才建。

`heavy` 档位在此之上增加：必须写的 `docs/architecture.md` 草案、第一个切片的一页 Stage brief（含环境/数据边界表，AC 表写明证据层）、以及在重叠或并行时才建的迷你 change map。两个档位都不生成阶段状态文件、生成的状态块、追溯矩阵或门禁运行器。见 [`references/profiles.md`](skills/stage-openspec-init/references/profiles.md)。

模板是中文优先的示例；生成文档使用项目主语言，模板内容可翻译。OpenSpec 结构标题和 `SHALL`/`MUST` 保持英文。

## 安全约束

- 不静默全局安装、升级、`sudo` 或 `latest`；
- 不自动批准、archive、commit、宣布交付退出或宣称生产可用；
- 不伪造认证、真实数据证据、阈值、测试结果或上游成功；
- 不用 `openspec/templates/` 复制流程，不建本地 wrapper；
- 不读取 `.env` 值、token、客户数据或未脱敏样本；
- 不把任何红线降级为 L1：生产/预生产、真实数据或真实凭据、对外暴露、关闭鉴权、`GRANT`/`REVOKE`、新建基础设施、不可逆操作，一律停下来确认；
- 不为了让检查通过而删除断言或放宽 skip；
- 未知信息写成开放决策，不编造事实。

## 仓库结构

```text
skills/
  stage-openspec-init/
    SKILL.md
    assets/            # 复制到目标仓库的模板
      governance/      # check_env_level.py + README.md，复制为 scripts/governance/
    references/        # 工具链与档位说明
  stage-project-bootstrap/
    SKILL.md
  stage-change-workflow/
    SKILL.md
docs/
  DESIGN.md
  GLOSSARY.zh-CN.md
  WALKTHROUGH.md
  installation.md
scripts/
  check-skills.mjs
.github/workflows/check.yml
```

## 开发

```bash
node scripts/check-skills.mjs
```

检查 frontmatter、skill 名称、必需资产、本地链接和误入的绝对路径；无第三方依赖。

## 兼容性

- OpenSpec CLI：**2.1.0**（安装时固定；其他版本如实报告，命令行为与文档一致就继续）
- Node.js：**>= 22.20.0**
- Agent：Claude Code、Codex，或其他能读 `SKILL.md`、能运行 shell 的 agent
- 版本：skill 契约稳定前保持 `0.x`；项目里使用时固定仓库 revision

## 贡献

见 [`CONTRIBUTING.md`](CONTRIBUTING.md)。修改工作流模型前先开 issue 讨论。

## 许可证

MIT，见 [`LICENSE`](LICENSE)。
