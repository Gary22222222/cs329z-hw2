"""Run the pinned HW2 Harbor agent against the NCSA Lumen endpoint."""

import os
import shutil
import subprocess
import sys


LUMEN_URL = "https://lumen.ncsa.illinois.edu/v1"


def main(args: list[str]) -> int:
    if not args or args == ["--help"]:
        print("Usage: uv run --locked --env-file .env python run_lumen.py [Harbor run options]")
        print("Example options: --path tasks/humaneval-0 --n-attempts 1 --yes")
        return 0

    key = os.environ.get("LUMEN_API_KEY", "").strip()
    model = (os.environ.get("LUMEN_GRADING_MODEL") or os.environ.get("LUMEN_MODEL") or "").strip()
    if not key or not model:
        print("Set LUMEN_API_KEY and LUMEN_MODEL (or LUMEN_GRADING_MODEL) in .env.", file=sys.stderr)
        return 2
    if any(arg.split("=", 1)[0] in {
        "--agent", "-a", "--agent-import-path", "--model", "-m", "--env-file",
    } for arg in args):
        print("The Lumen launcher sets the agent, model and provider environment.", file=sys.stderr)
        return 2

    harbor = shutil.which("harbor")
    if not harbor:
        print("Harbor was not found. Run this launcher through uv.", file=sys.stderr)
        return 2

    env = dict(os.environ)
    env.pop("LUMEN_API_KEY", None)
    # Harbor forwards the generic key instead of OPENAI_API_KEY when it is set.
    env.pop("MSWEA_API_KEY", None)
    env.update(
        OPENAI_API_KEY=key,
        OPENAI_BASE_URL=LUMEN_URL,
        OPENAI_API_BASE=LUMEN_URL,
    )
    model_name = f"openai/{model.removeprefix('openai/')}"
    return subprocess.run(
        [harbor, "run", "--agent-import-path", "pinned_agent:MiniSweAgent",
         "--model", model_name, *args],
        env=env,
        check=False,
    ).returncode


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
