![Agent Evals: CS329Z Assignment 2](assets/agent-evals.png)

# CS329Z Assignment 2: Building an Evaluation Task

This is the starter repository for Assignment 2.

**Start by reading the handout, [`cs329z_assignment2_evaluation.pdf`](cs329z_assignment2_evaluation.pdf), in this directory.**
It states every problem and what is graded. This file covers setup, the
commands you will run, and where things are.

## Layout

```text
cs329z_assignment2_evaluation.pdf  # assignment handout
tasks/humaneval-0/                 # example Harbor task used in Section 3
writeup/                           # response files and report templates for each section
check_submission.py                # lists anything missing from your submission
pinned_agent.py                    # pins mini-SWE-agent's versions (do not edit)
.env.example                       # template for your .env
pyproject.toml                     # pinned dependencies (Harbor, matplotlib)
uv.lock                            # reproducible Python environment
```

## Setup

1. Install [uv](https://docs.astral.sh/uv/) and Docker.
2. Create your `.env` file and add your API key:

   ```bash
   cp .env.example .env
   ```

   The file is gitignored. Do not commit it.
3. Install the dependencies and check Harbor:

   ```bash
   uv sync
   uv run harbor --version
   ```

See Section 2 of the handout for full setup instructions.

On an Apple Silicon Mac, the SWE-bench task in Section 3.2 needs
`export DOCKER_DEFAULT_PLATFORM=linux/amd64` first (see the handout).

Run every command with `uv run` from the repository root.
Need another package? Use `uv add <package>`, not `pip install`.
Commit the updated `pyproject.toml` and `uv.lock`.

## Run a local evaluation with NCSA Lumen

Copy `.env.example` to `.env` if needed. Set `LUMEN_API_KEY` and set
`LUMEN_MODEL` to the model ID shown on your Lumen Connect page. You can also
use the HW1-style `LUMEN_GRADING_MODEL` override. The launcher forwards the
Lumen endpoint and key to the pinned mini-SWE-agent. Keep Docker Desktop
running for local evaluations.

**Maintenance note.** Local credentials belong in the ignored `.env` file.
Leave credential values blank in `.env.example`. The launcher maps Lumen to
Harbor 0.18's OpenAI-compatible environment variables for the child process.
Change the model in `.env` when switching Lumen models. Never paste the key
into a command, a launcher argument, a log, or a commit.


```powershell
uv sync --locked
uv run --locked --env-file .env python run_lumen.py --path tasks/humaneval-0 --n-attempts 1 --job-name humaneval-lumen --yes
```

Oracle runs use the original Harbor command. For graded model runs, use the
model and settings specified in the handout. A Lumen run with a different
model is a separate local evaluation.

## Before you submit

Check that every expected file and run artifact is in place:

```bash
uv run python check_submission.py
```

It lists anything missing and any unanswered placeholders left in your responses.

Then upload your repository to Gradescope with its GitHub integration (due 11/23).
Keep your repository private.

## Acknowledgements

This assignment was designed and built by John Yang for Stanford's CS329Z
Engineering AI Agents course with lots of help from Claude Opus 5.5. We owe a
debt of gratitude to the various people who shared thoughts and feedback on
this assignment. In particular we would like to highlight Michael Ryan, Diyi
Yang, Shreyas Sharma, and Anantharaman Iyer.

If you would like to use this assignment for your course you are welcome to do
so with brief attribution. It is released under the MIT license (see
`LICENSE`).
