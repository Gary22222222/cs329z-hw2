# CS329Z Assignment 2 · Problem 1–7 实现计划

依据 [作业讲义](cs329z_assignment2_evaluation.pdf) 第 4–11 页。先验证 Docker 和 Harbor，再跑 HumanEval oracle。随后完成三次模型评测，最后用三条真实轨迹生成图表。

## 1. 验证 Docker

- 在 Windows 上使用 Docker Desktop 的 Linux 容器。运行 `docker pull ubuntu:22.04`，再执行 `docker run --rm -it ubuntu:22.04 bash`。
- 在容器中执行 `cat /etc/os-release`，确认系统是 Ubuntu 22.04。
- 将实际命令与输出写入 [Section 2 答卷](writeup/2_basics/responses.md)。

## 2. 验证 Harbor

- 在仓库根目录执行 `uv sync`、`uv run harbor --version`、`uv run harbor --help` 和 `docker version`。
- 确认 Harbor 能输出版本、Docker Client 能连接 Docker Server。在 Section 2 答卷记录输出，并说明 `harbor run` 和 `harbor view` 的用途。

## 3. 运行 HumanEval Oracle

- 阅读 `tasks/humaneval-0/` 下的 `task.toml`、`instruction.md`、`environment/`、`tests/` 和 `solution/`。
- 使用 `--path tasks/humaneval-0 --agent oracle --job-name humaneval-oracle` 运行，确认 verifier 日志与 reward，预期 reward 为 `1`。
- 在 [Section 3 答卷](writeup/3_run_example_tasks/responses.md) 每问写 3–5 句。说明 agent 与 verifier 的文件可见范围及其意义、从 `uv run harbor run --help` 找出的两个其他 agent scaffold 和两个其他环境后端，以及 Harbor 如何运行私有测试并读取 `/logs/verifier/reward.txt`。

## 4. 运行 HumanEval 模型评测

- 从 `.env.example` 创建本地 `.env`，配置 `GEMINI_API_KEY` 或 `OPENROUTER_API_KEY`。密钥保留在本地。
- 在仓库根目录用 PowerShell 运行下面的完整命令。使用 OpenRouter 时，将模型名替换为 `openrouter/google/gemini-3.8-flash`。

  ```powershell
  $env:UV_CACHE_DIR = Join-Path $PWD '.harbor\uv-cache'
  $env:PYTHONIOENCODING = 'utf-8'
  uv run --locked harbor run --path tasks/humaneval-0 --job-name humaneval-agent --agent-import-path pinned_agent:MiniSweAgent --model gemini/gemini-3.8-flash --env-file .env --n-attempts 1 --n-concurrent 1 --jobs-dir writeup/3_run_example_tasks/artifacts --yes
  ```

- 使用 NCSA Lumen 本地跑 DeepSeek 时，在 `.env` 配置 `LUMEN_API_KEY` 和 `LUMEN_MODEL`，然后运行以下代码块。启动器读取现有模型配置，讲义指定的提交模型仍为 Gemini 3.8 Flash。

  ```powershell
  $env:UV_CACHE_DIR = Join-Path $PWD '.harbor\uv-cache'
  $env:PYTHONIOENCODING = 'utf-8'
  uv run --locked --env-file .env python run_lumen.py --path tasks/humaneval-0 --n-attempts 1 --n-concurrent 1 --job-name humaneval-lumen --jobs-dir writeup/3_run_example_tasks/artifacts --yes
  ```
- 保留轨迹、verifier 日志和 reward。每问写 3–5 句，概括 agent 使用的文件和命令，引用一个影响结果的具体步骤，并根据证据判断评分是否反映解答质量。

## 5. 运行 SWE-bench Verified

- 执行 `uv run harbor tasks download swe-bench/django__django-11099@2 --output-dir tasks`，阅读任务的 issue、环境和 verifier。
- 在仓库根目录运行以下 PowerShell 命令。使用 OpenRouter 时，将模型名换成 `openrouter/google/gemini-3.8-flash`。

  ```powershell
  $env:UV_CACHE_DIR = Join-Path $PWD '.harbor\uv-cache'
  $env:PYTHONIOENCODING = 'utf-8'
  uv run --locked harbor run --path tasks/django__django-11099 --job-name swebench-django-11099 --agent-import-path pinned_agent:MiniSweAgent --model gemini/gemini-3.8-flash --env-file .env --n-attempts 1 --n-concurrent 1 --jobs-dir writeup/3_run_example_tasks/artifacts --yes
  ```

- 如需用 `.env` 里配置的 Lumen DeepSeek 做本地试跑，使用以下命令。

  ```powershell
  $env:UV_CACHE_DIR = Join-Path $PWD '.harbor\uv-cache'
  $env:PYTHONIOENCODING = 'utf-8'
  uv run --locked --env-file .env python run_lumen.py --path tasks/django__django-11099 --job-name swebench-django-11099-lumen --n-attempts 1 --n-concurrent 1 --jobs-dir writeup/3_run_example_tasks/artifacts --yes
  ```
- 每问写 3–5 句，说明代码定位和修改、用到的仓库上下文、相较 HumanEval 的难点，以及 verifier 日志如何支持对最终评分的判断。

## 6. 运行 Terminal-Bench 2.1

- 执行 `uv run harbor tasks download terminal-bench/model-extraction-relu-logits@3 --output-dir tasks`，阅读任务指令、环境和 verifier。
- 使用 `--path tasks/model-extraction-relu-logits --job-name terminal-bench-model-extraction` 运行一次模型评测。
- 每问写 3–5 句，概括信息收集和解题策略，指出一次有效进展和一次受阻，分析 verifier 是否体现部分进展，以及终端环境如何影响计划、验证和恢复。评测完成并保留证据即可接受模型获得 `0` 分。

### 第 3–6 题共用运行参数

- 以上任务参数接在 `uv run harbor run` 后，再追加 `--n-attempts 1 --n-concurrent 1 --jobs-dir writeup/3_run_example_tasks/artifacts --yes`。
- 第 4–6 题还需追加 `--agent-import-path pinned_agent:MiniSweAgent --model <MODEL> --env-file .env`。Gemini API 使用 `gemini/gemini-3.8-flash`，OpenRouter 使用 `openrouter/google/gemini-3.8-flash`。
- 每次运行后执行 `uv run harbor view writeup/3_run_example_tasks/artifacts`，检查相应 job 的结果，记录写答卷所需的步骤与日志。

## 7. 分析三条模型轨迹

用 Matplotlib 比较第 4–6 题的三条轨迹，将 PNG 保存到 `writeup/3_run_example_tasks/`。

| 图表 | 统计口径 |
| --- | --- |
| `effort-distribution.png` | 按主要目的将每次 Bash 调用归为查看、编辑、测试、调试或其他。比较各任务的调用占比，并标注总调用数。 |
| `bash-command-usage.png` | 统计实际调用的命令行程序。对可辨识的管道和复合命令按子命令计数，并在图注说明规则。 |
| `exploration-to-implementation.png` | 以工具调用序号绘制三条时间线，标出首次修改目标代码或生成目标产物的调用，并标注其相对位置。 |

每图加上任务标签、指标和计数口径，使读者可独立读图。在 Section 3 答卷为每图写 2–3 句，说明测量对象、计算方法和结论。删除模板中未选用的图表小节。

## 4. 求职项目 · 可靠工具调用 Agent 与 Harbor 评测

### 4.1 项目目标与能力

项目名称为 **Fault-Tolerant Tool-Calling Agent Evaluation**，任务 ID 为 `recoverable-tool-agent`。以美国 Agent 工程实习的作品展示为目标，完成可运行的工具调用工作流、故障恢复实现与独立评测环境。结合讲义第 4 节的技术要求，产出可复现的 Docker 环境、Harbor 任务、Oracle、结果 verifier 和完整模型轨迹。

场景是客服补发工单处理。Agent 读取工单、查询政策与订单、调用补发工具、记录结果。重点解决服务已提交但客户端超时、重复请求及进程中断后的恢复。工程能力覆盖工具调用、编排、持久化状态、幂等性、受限重试、可观测性与评测。当前处于设计阶段，尚未实现或验证。

项目包含业务执行器和外层 coding agent 评测。业务执行器提供工具调用与恢复能力，Harbor 中的 mini-SWE-agent 阅读存在缺陷的执行器、探索日志、修改代码并验证。业务执行器接收结构化工单，黑盒测试用确定性工单与可控故障验证恢复行为。独立的 Lumen DeepSeek 适配器提供真实模型端到端演示，展示订单查询、政策事实读取与工具选择。

### 4.2 技术架构与任务资产

- Python 实现执行器与 CLI，SQLite 持久化请求、步骤、工具结果和恢复状态。本地工具服务独立存储订单及补发记录。
- 工具接口包含政策查询、订单查询、创建补发及按请求键查询操作结果。定义结构化参数和返回值，校验工具参数并记录调用事件。
- 在请求开始时持久化稳定幂等键，工具服务以该键约束副作用。客户端遇到不确定结果时通过同一键恢复，进程重启后沿用已有请求身份。
- 明确状态转换、重试错误类型、重试上限、输入输出 schema，以及政策拒绝和永久错误的处理方式。
- 提供合成数据、政策、样例工单、失败日志与存在缺陷的代码。被评测模型需要跨文件探索、修改、执行测试并根据观察调整。
- Docker 固定运行依赖，干净 checkout 可构建和运行。故障通过可控注入产生，测试不依赖随机网络延迟或外部 API。

Harbor 任务目录按以下结构组织。

```text
tasks/recoverable-tool-agent/
  instruction.md              # 问题、运行入口、完整行为契约与验收要求
  task.toml                   # 运行配置、资源与超时
  environment/
    Dockerfile
    app/                      # 有缺陷的起始执行器、工具服务及数据
  solution/
    solve.sh                  # 可重放的参考修复
  tests/
    test.sh                   # verifier 入口
    test_outputs.py           # 独立行为测试与故障注入
  artifacts/                  # Oracle 与五次模型运行的完整结果
  report.pdf                  # 一页技术摘要
```

Dockerfile 只复制运行必需的起始文件。参考解和私有测试由 Harbor 在对应阶段提供，agent 工作时只能看到任务允许的资产。

### 4.3 验证设计与技术验收

| 场景 | 检查的真实结果 |
| --- | --- |
| 正常处理与政策拒绝 | 允许的工单完成补发，拒绝的工单无副作用，输出符合 schema |
| 重复请求 | 多次提交返回一致结果，工具服务仅产生一份补发订单 |
| 提交后超时 | 同一幂等键恢复已提交结果，工具服务无重复订单 |
| 中断后重启 | 从持久化状态恢复，已完成步骤结果保留 |
| 可重试及永久错误 | 重试有上限，永久错误终止，最终状态和错误信息正确 |
| 变化的输入与故障位置 | 使用新工单、新请求键和不同中断点仍满足契约 |

verifier 直接检查独立工具服务状态、数据库及 CLI 输出。每项公开要求都对应检查，每项私有检查都能追溯到公开契约。接受与 Oracle 不同的正确实现。

采用二元 reward，全部验收满足为 1，否则为 0，写入 `/logs/verifier/reward.txt`。另保存逐场景结果以展示部分进展。初始代码或空操作必须得 0，Oracle 通过相同 verifier 得 1。用缺少幂等性、缺少持久化、无限重试等错误或不完整实现检验 verifier，并验证一种替代正确实现。

### 4.4 实施里程碑

1. 定义契约和故障场景，画出请求与步骤状态转换，明确服务提交与客户端持久化之间的故障窗口。
2. 实现工具服务、故障注入、合成数据及起始执行器，确认核心恢复用例稳定暴露缺陷。
3. 实现正确执行器与 Oracle 修复，完成参数校验、持久化、稳定幂等键、有限重试和结构化事件日志。
4. 实现私有 verifier，执行空操作、错误解、不完整解、Oracle 和替代正确解检查。
5. 从干净 checkout 构建 Docker，通过 Harbor 运行 Oracle，验证完整生命周期、日志收集及 reward。
6. 固定任务版本，在同一个 job 中运行五次独立模型尝试，保存所有结果，分析失败与目标能力的关系。
7. 完成真实模型演示与英文技术材料，用实验数据支持项目描述。

### 4.5 模型实验与复现命令

使用 mini-SWE-agent + DeepSeek，沿用 .env 的 Lumen 模型配置。以下命令在仓库根目录运行。

```powershell
$env:UV_CACHE_DIR = Join-Path $PWD '.harbor\uv-cache'
$env:PYTHONUTF8 = '1'
$taskPath = 'tasks/recoverable-tool-agent'
uv run --locked harbor run --path $taskPath --agent oracle --n-attempts 1 --n-concurrent 1 --job-name recoverable-tool-agent-oracle-v2 --jobs-dir "$taskPath/artifacts" --yes
uv run --locked --env-file .env python run_lumen.py --path $taskPath --n-attempts 5 --n-concurrent 1 --job-name recoverable-tool-agent-deepseek-v2 --jobs-dir "$taskPath/artifacts" --yes
uv run --locked harbor view "$taskPath/artifacts"
```

逐次记录 reward、场景通过情况、耗时、token 或成本、恢复行为和副作用数量，并引用轨迹步骤解释失败原因。完整保留五次结果。任务应有现实用途、规格清楚、能够求解，难点来自跨步骤状态推理和恢复。五次实验作为初步证据，展示实际成功次数与失败类型。

### 4.6 求职展示与完成条件

- 可运行的业务执行器与工具服务，包含确定性工单测试和真实模型演示入口。
- 可从干净 checkout 复现的 Harbor 任务、满分 Oracle、可信 verifier、五次完整模型轨迹。
- 一段短演示呈现“工具已提交、客户端超时、重启、恢复结果”的过程，配合事件日志证明无重复副作用。
- 一张架构与恢复流程图，以及说明问题、设计取舍、测试方式和已知边界的英文项目介绍。
- 从 `writeup/4_create_tasks/report.tex` 生成一页技术摘要，写明能力、环境、初始资产、验证方法、五次结果和最有信息量的成败，保存为任务目录下的 `report.pdf`。
- 简历使用真实测量值描述实现与实验，能够解释幂等键、事务边界、不确定提交结果、恢复状态和 verifier 独立性。

课程技术验收融入以上阶段。公开展示前核对课程材料发布要求。MCP 接口与更多模型比较作为后续扩展，优先完成可复现的端到端链路。

## 最终验收

- 检查 Section 2 和 Section 3 答卷、四个命名 job 的结果以及三张 PNG。
- 运行 `uv run python check_submission.py`，核对 Section 2 和 Section 3 的缺项。同时核对第 4 节原创任务、Oracle、五次 DeepSeek artifacts 与一页报告。

精确开发契约见 [DEVELOPMENT_SPEC.md](DEVELOPMENT_SPEC.md) 和 [任务说明](tasks/recoverable-tool-agent/instruction.md)。
