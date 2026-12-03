# 开发文档 · 可靠工具调用 Agent 与评测

本文与 tasks/recoverable-tool-agent/instruction.md 共同定义实现契约。项目面向 Agent 工程实习展示，使用 DeepSeek、Python、SQLite、Docker 与 Harbor。任务的行为契约为英文，便于直接交给被评测模型。

业务执行器接收结构化工单，负责参数校验、稳定请求身份、持久化结果、受限重试与进程恢复。独立工具服务通过另一个 SQLite 数据库模拟外部提交。真实模型演示先查询合成订单政策，再选择补发工具。确定性评测中的 eligible 为输入事实，测量重点为执行器修复。

终态 completed、denied、failed 均缓存，重放优先于故障参数。三次瞬态错误返回 retryable，保留请求身份供后续恢复。并发保证适用于共享状态库和服务库的进程。参考实现串行执行本地工具调用，侧重可验证的恢复语义。

修正版实验使用 recoverable-tool-agent-deepseek-v2，配套 Oracle 为 recoverable-tool-agent-oracle-v2。第一次诊断实验中，并发测试错误地要求只调用一次工具。修正后检查只有一份订单，并遵守每次调用的重试预算。旧实验保留为诊断证据。

修正版五次 job 中有一次在 Agent 安装阶段出现 AgentSetupTimeoutError，尚未进入解题。保留该结果，使用 recoverable-tool-agent-deepseek-setup-retry 单独补跑一次。报告同时展示原始五次与补跑结果，区分基础设施失败和有评分的解题尝试。

实际演示模型为 deepseek-v4.1-flash-1017。首次执行注入提交后响应丢失，服务记录一份订单和两次调用。相同请求重放后仍为一份订单和两次调用。下文规定文件责任、状态机、命令、验收与边界。

## 已完成的验证

- 修正版 Harbor Oracle 得 1，Harbor 空操作基线得 0。
- 参考实现与独立的 JSON journal 实现均通过九组黑盒测试。起始代码、缺少重试、错误幂等键及缺少崩溃行为的实现被拒绝。
- 原始五次 DeepSeek job 为四次得 1、一次安装超时。补跑得 1，合计五次有评分的尝试全部通过。安装超时保留为基础设施错误。
- 真实 DeepSeek 工具调用与同请求重放均成功，fault-demo 中保留两份带时间戳的模型轨迹，独立数据库保持一份订单、两次工具调用。
- report.pdf 已生成，确认一页并检查了渲染图。experiment-summary.json 保留每条实验结果，task-manifest-v2.json 的核心文件哈希核对一致。

本轮五次有效尝试全部通过，当前实验展示了可复现的恢复评测流程。若研究模型能力边界，后续需要更多具有真实工程复杂度的任务和更多重复实验。

# Detailed implementation specification

## Purpose and scope

Build an internship portfolio project demonstrating durable tool execution and black-box agent evaluation. The normative input, output, failure, retry, concurrency and persistence contract is tasks/recoverable-tool-agent/instruction.md. Every implementation and verifier must follow that contract. The deterministic execution core and live model adapter are implemented. Final empirical results and the report are produced after the frozen five-attempt evaluation.

## Architecture

runner.py parses CLI and JSON, executor.py owns request identity and local state, tools.py models an independently committed idempotent service. SQLite databases are separate. A service commit can survive local transaction rollback. Identity is persisted before tool calls. The reference implementation serializes workers with BEGIN IMMEDIATE, calls tools with the original request ID, then commits terminal results. SQLite releases locks after process exit. Retryable outcomes preserve identity but permit later work. Replays of terminal outcomes make no tool calls.

## State machine

Unseen valid input becomes pending after identity is committed. Pending becomes completed, denied or failed. Three transient errors leave it pending and return retryable. Terminal states are immutable. Reusing identity with different input returns conflict at any state. Invalid input creates no service side effects. Crash injection exits 75 between successful service return and local result commit, leaving durable identity and a recoverable service record.

## Reproducibility and verification

Use the digest-pinned Python Docker image and standard library only. Harbor task files follow the supplied example. The verifier runs candidate CLI processes and checks stdout, exit codes and independent service state. Tests cover replay, input validation, denial, permanent failure, bounded transient retries, ambiguous commits, restarts, conflicting identities and concurrent processes. Binary reward is one only when all tests pass. Detailed unittest output remains available. Oracle copies the reference executor and uses the identical verifier. Initial code must fail. Validate incomplete implementations and an alternative correct approach before claiming verifier validation complete.

## Model configuration

Use existing run_lumen.py and ignored .env LUMEN_MODEL / LUMEN_API_KEY configuration for DeepSeek. Preserve the resolved model identifier in job artifacts. Five independent attempts run together with n-attempts=5 and n-concurrent=1. Frozen evaluation job name is recoverable-tool-agent-deepseek-v2. Never print credentials. Preserve failures and all trajectories. External model availability and Docker are runtime dependencies.

## Delivery sequence

1. Validate reference and initial implementations locally.
2. Build clean Docker environment and run Harbor Oracle with reward 1.
3. Validate faulty variants and a correct alternative.
4. Run five DeepSeek attempts with the frozen task version.
5. Implement live model adapter and structured event demonstration using the same contract.
6. Produce architecture diagram, truthful measurements and one-page PDF from actual attempts.

## Commands

PowerShell from repository root. Set UV_CACHE_DIR to .harbor/uv-cache and PYTHONUTF8 to 1.

```powershell
uv run --locked harbor run --path tasks/recoverable-tool-agent --agent oracle --n-attempts 1 --n-concurrent 1 --job-name recoverable-tool-agent-oracle-v2 --jobs-dir tasks/recoverable-tool-agent/artifacts --yes
uv run --locked --env-file .env python run_lumen.py --path tasks/recoverable-tool-agent --n-attempts 5 --n-concurrent 1 --job-name recoverable-tool-agent-deepseek-v2 --jobs-dir tasks/recoverable-tool-agent/artifacts --yes
```

## Completion evidence

A complete project requires passing Oracle artifacts, an initial reward of zero, verifier robustness checks, five DeepSeek attempts, live model demo, technical documentation and one-page report. Missing artifacts must be reported as pending. No empirical success or difficulty claims precede actual experiments.

Generate the PDF after both the v2 batch and setup-recovery job finish. The report uses temporary authoring dependencies, while the task runtime uses only the Python standard library.

```powershell
uv run --no-project --with reportlab --with pymupdf python tasks/recoverable-tool-agent/build_report.py
```

The script reads actual trial artifacts, preserves the original setup failure in its table, and renders a preview. It fails if the report exceeds one page or either experiment is unfinished.

## Implementation decisions

The simulated service is a local Python tool implementation with its own SQLite database. It models the commit boundary of a remote service without introducing transport nondeterminism. The live adapter uses DeepSeek function calling over the existing Lumen endpoint. It exposes lookup_order and replace_order, checks order identity, and requires observed order facts before allowing replacement. The demonstration uses synthetic policy facts. The benchmark input supplies eligibility as a validated boolean, so model policy interpretation is outside the benchmark capability.

Terminal result caching covers both failed and denied decisions. A transient budget applies per CLI invocation, including restarted invocations. A crash flag is honored only after a successful uncached tool return. Replaying a cached terminal result returns it immediately even when crash or fault flags are supplied. These flags configure the simulated service and do not change request identity.

The current implementation serializes all requests sharing a state database while performing local tool calls. This is a deliberate throughput tradeoff for a small reproducible task. Across distinct state databases, the service's request key still protects order uniqueness, but cross-database identity conflict detection is outside the contract. Production distribution would require leases, reconciliation and operational limits beyond this implementation.

The verifier launches subprocesses so process crashes and database reconnection are real. Counts are read by the verifier directly from the independent service database. Correct implementations can use any local state representation. A separate JSON-document journal implementation passed the same tests during development.

## Model demo

```powershell
uv run --locked --env-file .env python demo/recoverable_tool_agent/run.py --workdir demo/recoverable_tool_agent/artifacts
```

The demo performs at most eight model turns with a 120-second HTTP timeout per turn. Tool arguments must identify the configured synthetic order exactly. Unknown tools or invalid arguments become tool error observations. Each successful run writes trajectory.json with the resolved model and messages. Credentials are passed only in the HTTP authorization header. Tool results contain synthetic data. Reuse workdir and request-id to demonstrate replay. Use a new workdir for an independent run.

## Architecture

```mermaid
flowchart TD
    D[DeepSeek tool-calling demo] --> E[Reference executor]
    H[Harbor coding agent] --> B[Buggy executor workspace]
    B --> T[Independent replacement tool]
    E --> T
    E --> S[(Local request state)]
    T --> O[(Service orders and call counts)]
    V[Hidden verifier] --> B
    V --> O
    V --> R[Reward and detailed test results]
```

## Local verifier checks

```powershell
python tasks/recoverable-tool-agent/tests/validate_candidates.py
```

This checks the reference, an alternative correct implementation, starting code and three targeted faulty variants. The equivalent app-specific verifier command uses APP_DIR to point at a directory containing runner.py, executor.py and tools.py. Do not copy the reference into the task's environment/app directory, since that would remove the benchmark's starting defects.

