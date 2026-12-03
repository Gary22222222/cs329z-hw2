# Section 3: Run Example Tasks

## 3.1 Task 1: HumanEval

**Problem 3 (`run-example-task`)**

1. Which files are available to the agent while it works, and which files become available only during verification? Why does this separation matter?

   The agent receives the contents of `instruction.md` as its prompt and works on
   `/app/humaneval_0.py`, which the Dockerfile copies into the container. Harbor adds
   the private `tests/test.sh` and `tests/test_outputs.py` under `/tests` during
   verification. The reference script `solution/solve.sh` is used by the oracle.
   Keeping the tests private lets the verifier measure the behavior of the completed
   function on cases the agent did not see while working.

2. Run `uv run harbor run --help`. Name two agent scaffolds other than `oracle` and two environment backends other than Docker. What distinct role does each category play?

   The help output lists `mini-swe-agent` and `codex` as agent scaffolds. It lists
   `daytona` and `e2b` as environment backends. A scaffold handles the agent loop
   and turns model decisions into tool calls, while a backend provisions the
   workspace and executes commands in it.

3. Trace the verification process after the agent finishes: which file does Harbor execute, where do the private tests come from, and how is the final reward communicated back to Harbor?

   After the agent finishes, Harbor copies the task's local `tests/` directory to
   `/tests` and executes `/tests/test.sh`. The script runs
   `/tests/test_outputs.py`, which imports the implementation from `/app` and
   checks its behavior with seven assertions. The script writes `1` on success or
   `0` on failure to `/logs/verifier/reward.txt`, which Harbor reads as the reward.
   In the [oracle run](artifacts/humaneval-oracle/result.json), the verifier returned
   [a reward of 1](artifacts/humaneval-oracle/humaneval-0__VEWKfuw/verifier/reward.txt).

**Problem 4 (`run-example-agent`)**

This analysis uses mini-SWE-agent 2.4.6 with DeepSeek V4.1 Flash
(`deepseek-v4.1-flash-1017`) through NCSA Lumen. The handout specifies Gemini
3.8 Flash for the submitted run. [Local run summary](artifacts/humaneval-lumen-retry/result.json)

1. Summarize the agent's approach. Which files and commands did it use?

   In step 3, the agent used `ls -la` and `cat` to inspect `/app` and read
   `humaneval_0.py`. In step 4, it used a Python script to replace the function
   stub with two loops that check each pair of distinct indices once. It then
   printed the modified file with `cat` and ran six Python assertions, all of
   which passed. In step 5, it issued mini-SWE-agent's submission signal.
   [Agent trajectory](artifacts/humaneval-lumen-retry/humaneval-0__5K2Wf8w/agent/trajectory.json)

2. Identify one decision in the trajectory that helped or hurt the final result. Cite the relevant step.

   In step 4, the agent chose to start the inner loop at `i + 1`. This compares
   each pair of distinct positions once and still lets equal values at different
   positions count as a pair. The choice also makes the function return
   `False` for inputs with fewer than two elements, which the agent confirmed
   with its own assertions. [Agent trajectory, step 4](artifacts/humaneval-lumen-retry/humaneval-0__5K2Wf8w/agent/trajectory.json)

3. Did the verifier reward accurately reflect the quality of the agent's solution? Why or why not?

   Yes, the reward of `1.0` reflects the implementation's correctness on the
   behaviors covered by the seven private assertions. The verifier checks both
   positive and negative cases, including equal values at distinct positions
   with a positive threshold. The implementation also uses the required strict
   comparison, and the agent's own assertions cover empty and singleton inputs
   and a zero threshold. The binary verifier score measures tested correctness,
   with time complexity outside its scope.
   [Private tests](../../tasks/humaneval-0/tests/test_outputs.py)
   [Verifier reward](artifacts/humaneval-lumen-retry/humaneval-0__5K2Wf8w/verifier/reward.txt)

## 3.2 Task 2: SWE-bench Verified

**Problem 5 (`run-swebench-agent`)**

This analysis uses the Lumen rerun with mini-SWE-agent 2.4.6 and
`deepseek-v4.1-flash-1017`. The handout specifies Gemini 3.8 Flash for the submitted run.
[Rerun summary](artifacts/swebench-django-11099-lumen-retry/result.json)

1. Summarize the agent's approach. How did it locate the relevant code, and what change did it make?

   In steps 3–4, the agent used `find` to locate
   `/testbed/django/contrib/auth/validators.py` and `grep` to find the username
   validator tests. In step 7, it confirmed that both validators accepted a
   username with a trailing newline. In step 8, it used `sed` to replace the
   `^` and `$` regex anchors with `\A` and `\Z` in both the ASCII and Unicode
   username validators. The change enforces matching through the true end of
   the string while preserving the allowed character class.
   [Agent trajectory](artifacts/swebench-django-11099-lumen-retry/django__django-11099__fd5wf7F/agent/trajectory.json)

2. Identify one point where the agent used repository context that would not exist in a self-contained HumanEval task.

   In step 4, the agent searched Django's existing `tests/auth_tests/` tree
   and found tests for both validator classes in `test_validators.py`. Those
   tests gave it a repository-specific test target spanning the two
   implementations. In step 12, it used Django's own test runner to execute
   that module against the patched checkout.
   [Agent trajectory](artifacts/swebench-django-11099-lumen-retry/django__django-11099__fd5wf7F/agent/trajectory.json)

3. Compare this trajectory with the HumanEval trajectory. What made this task more difficult to understand, modify, or verify?

   The HumanEval agent opened the exact file named in the prompt, filled in a
   single function, and ran direct Python assertions. The Django agent first
   had to locate the checkout, identify both affected classes, and confirm
   how the existing regex behaved through Django's validator interface.
   Verification took additional iterations because imports needed `pytz`,
   the test runner needed the checkout on `PYTHONPATH`, and SQLite support
   needed `sqlparse`. After resolving those issues in steps 5–11, the agent
   confirmed in step 12 that all 22 tests in the targeted module passed.
   [HumanEval trajectory](artifacts/humaneval-lumen-retry/humaneval-0__5K2Wf8w/agent/trajectory.json)
   [Django trajectory](artifacts/swebench-django-11099-lumen-retry/django__django-11099__fd5wf7F/agent/trajectory.json)

4. Did the final reward accurately reflect the quality of the agent's solution? Support your answer with evidence from the verifier logs.

   Yes, the reward of `1.0` reflects success on the verifier's targeted
   checks. The verifier report records that the patch applied successfully and
   marks the task as resolved. All three `FAIL_TO_PASS` tests passed, including
   both username validator tests, and all 19 `PASS_TO_PASS` tests continued to
   pass. This confirms the fix and the absence of regressions in the
   benchmark's selected tests.
   [Verifier report](artifacts/swebench-django-11099-lumen-retry/django__django-11099__fd5wf7F/verifier/report.json)

## 3.3 Task 3: Terminal-Bench 2.1

**Problem 6 (`run-terminal-bench-agent`)**

This analysis uses mini-SWE-agent 2.4.6 with `deepseek-v4.1-flash-1017` through
NCSA Lumen. The handout specifies Gemini 3.8 Flash for the submitted run.
[Run summary](artifacts/terminal-bench-model-extraction-lumen/result.json)

1. Summarize the agent's approach. What information did it gather, and what solution strategy did it pursue?

   In step 3, the agent listed the files in `/app` and inspected `forward.py`
   to understand the inputs and outputs available to its script. It tried
   several numerical prototypes and compared their candidate directions
   against the locally available reference. It then consolidated the approach
   in `/app/steal.py` and generated a `20 × 10` output array, which it checked
   before submitting in step 19.
   [Agent trajectory](artifacts/terminal-bench-model-extraction-lumen/model-extraction-relu-logits__QFXuaJi/agent/trajectory.json)

2. Identify one point where the agent made meaningful progress and one point where its approach broke down or became unproductive.

   In steps 14–15, the agent reduced the workload and completed a timed run
   in 11.3 seconds, producing the expected array shape in its local run.
   In step 16, it used cosine similarity against the local reference as a
   success check. That check showed close directional agreement locally, but
   the verifier's row-matching assertion later failed on 13 rows. The local
   check gave the agent confidence without establishing that its output met
   the verifier's criterion.
   [Agent trajectory](artifacts/terminal-bench-model-extraction-lumen/model-extraction-relu-logits__QFXuaJi/agent/trajectory.json)
   [Verifier output](artifacts/terminal-bench-model-extraction-lumen/model-extraction-relu-logits__QFXuaJi/verifier/test-stdout.txt)

3. What evidence does the verifier provide beyond the scalar reward? Does it capture partial progress on this task?

   The verifier ran its row-matching assertion and listed the 13 reference
   rows it could not match under its scaled tolerance. That list provides
   finer-grained evidence of partial progress by identifying the rows that
   failed and implying that the remaining rows had matches. The assertion
   requires every row to match, so the scalar reward remains `0.0`.
   [Verifier output](artifacts/terminal-bench-model-extraction-lumen/model-extraction-relu-logits__QFXuaJi/verifier/test-stdout.txt)

4. How did the open-ended terminal environment affect the agent's ability to plan, test its assumptions, and recover from mistakes?

   The terminal let the agent create temporary prototypes, inspect intermediate
   outputs, and revise its script before producing the final array. It
   recovered from a failed import in steps 4–5 by setting `PYTHONPATH`, and
   it switched to Python timing after the shell lacked `time` in step 11.
   These tools made local iteration straightforward, but the agent chose its
   own validation metric and did not discover the gap between that metric and
   the verifier's row-matching check before submission.
   [Agent trajectory](artifacts/terminal-bench-model-extraction-lumen/model-extraction-relu-logits__QFXuaJi/agent/trajectory.json)

## 3.4 Analyzing Agent Trajectories

**Problem 7 (`analyze-trajectories`)**

The figures use one DeepSeek V4.1 Flash trajectory per benchmark, from the
Lumen runs analyzed in Problems 4?6.

### `effort-distribution.png`

How did the agent distribute its effort across activities such as inspecting files, editing code, running tests, and debugging?

![Bash calls by primary purpose across the three tasks](effort-distribution.png)

I manually assigned each Bash call one primary purpose and divided the counts
by all calls in that trajectory, including the submission signal. HumanEval
combined its edit and checks in one call, which I counted as editing.
Debugging was the largest category in SWE-bench (4 of 12 calls), while
testing was the largest in Terminal-Bench (7 of 17).

### `bash-command-usage.png`

What command-line programs and command patterns did mini-SWE-agent use across the three trajectories, and how did their use vary by task?

![Counts of selected command-line programs across the three tasks](bash-command-usage.png)

I counted the explicit occurrences of four selected programs in the recorded
shell commands, grouping `python` and `python3` and counting explicit
subcommands and pipeline stages separately. Each written command counts once,
including a command inside a loop or an attempted command that failed.
Terminal-Bench had 17 Python invocations across its prototypes and repeated
checks, while SWE-bench had the only two `pip` invocations, both for test
dependencies.

### `exploration-to-implementation.png`

At what points did each agent appear to transition from exploring the task to implementing a solution?

![First deliverable edit on each normalized Bash-call timeline](exploration-to-implementation.png)

I marked the first Bash call that wrote to the submitted solution file and
divided its one-based position by the trajectory's total call count.
HumanEval first edited on call 2 of 3, while SWE-bench and Terminal-Bench
both first edited on call 6. Terminal-Bench reached that edit earlier as a
fraction of its trajectory (6 of 17 versus 6 of 12) because more calls
followed the initial edit.
