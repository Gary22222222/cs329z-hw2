"""Generate the one-page technical summary from completed experiment artifacts."""
import json
from pathlib import Path
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

TASK = Path(__file__).resolve().parent
JOB = TASK / "artifacts/recoverable-tool-agent-deepseek-v2"
job = json.loads((JOB / "result.json").read_text())
if not job.get("finished_at"):
    raise SystemExit("Five-attempt experiment is still running")
trials = []
for folder in sorted(JOB.iterdir()):
    if folder.is_dir() and (folder / "result.json").exists():
        trials.append((folder, json.loads((folder / "result.json").read_text())))
trials.sort(key=lambda item: item[1]["started_at"])
if len(trials) != 5:
    raise SystemExit("Expected exactly five completed trials")
supplement = TASK / "artifacts/recoverable-tool-agent-deepseek-setup-retry"
supplement_job = json.loads((supplement / "result.json").read_text())
if not supplement_job.get("finished_at"):
    raise SystemExit("Infrastructure recovery attempt is still running")
for folder in supplement.iterdir():
    if folder.is_dir() and (folder / "result.json").exists():
        trials.append((folder, json.loads((folder / "result.json").read_text())))
styles = getSampleStyleSheet()
styles["BodyText"].fontSize = 9
styles["BodyText"].leading = 12
story = []
def paragraph(text):
    story.append(Paragraph(text, styles["BodyText"]))
    story.append(Spacer(1, 7))
story.append(Paragraph("Recoverable Tool-Calling Agent Evaluation", styles["Title"]))
paragraph("The task measures repair of durable execution across ambiguous external commits, process restarts, duplicate requests and concurrent workers. The evaluated coding agent explores a small Python repository, implements a repair, and tests its behavior.")
paragraph("The environment uses a digest-pinned Python Docker image, standard library, a deliberately defective executor and CLI, and an independent SQLite-backed tool service. Deterministic faults model pre-commit failures, lost post-commit responses and permanent errors. Request identity is persisted separately from external side effects.")
paragraph("Verification uses nine black-box test groups check schema validation, denial, immutable identity, terminal replay, bounded retries, ambiguous commits, real process crashes and concurrency. Binary reward is 1 only when all groups pass. Oracle passed through Harbor. Initial code and three faulty variants fail. A distinct JSON-journal implementation passes.")
rows = [["Attempt", "Reward", "Elapsed (s)", "Input tokens", "Output tokens"]]
rewards = []
for index, (folder, trial) in enumerate(trials, 1):
    reward = (trial.get("verifier_result") or {}).get("rewards", {}).get("reward", "N/A")
    rewards.append(reward)
    elapsed = "N/A"
    if trial.get("started_at") and trial.get("finished_at"):
        elapsed = str(round((datetime.fromisoformat(trial["finished_at"]) - datetime.fromisoformat(trial["started_at"])).total_seconds(), 1))
    agent = trial.get("agent_result") or {}
    rows.append([str(index), str(reward) if reward != "N/A" else "Error", elapsed, str(agent.get("n_input_tokens", "N/A")), str(agent.get("n_output_tokens", "N/A"))])
table = Table(rows, colWidths=[55, 55, 85, 95, 95])
table.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,0), colors.HexColor("#e5edf3")), ("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"), ("FONTSIZE",(0,0),(-1,-1),9), ("BOTTOMPADDING",(0,0),(-1,-1),8), ("GRID",(0,0),(-1,-1),0.3,colors.grey)]))
story.extend([table, Spacer(1, 12)])
paragraph("The model is DeepSeek via the existing Lumen configuration, with pinned mini-SWE-agent. The original five-attempt v2 job is retained, including an AgentSetupTimeoutError before solving. One supplementary attempt recovers this infrastructure failure. Successful solves: " + str(sum(value == 1 for value in rewards)) + "/" + str(sum(value != "N/A" for value in rewards)) + " scored attempts. The v2 batch and recovery both remain available, including the setup failure. Wall times include local setup and execution delays. This small experiment describes this task only.")
paragraph("During verifier validation, a diagnostic verifier incorrectly required one tool call under concurrent execution. The public contract required one order and consistent outcomes. That check was corrected before the v2 experiment; diagnostic artifacts remain separate. This distinguishes verifier defects from agent limitations.")
paragraph("In the trajectories, the second attempt's self-tests exposed concurrent conflicting inputs receiving completed results. The model revised identity and locking logic, then observed one successful request and conflicts for competing inputs before passing the independent verifier.")
paragraph("In the live demonstration, deepseek-v4.1-flash-1017 selected order lookup and replacement tools. A lost post-commit response produced one order across two tool calls. Replaying the same request returned the existing result. The model transcript and service database are retained.")
paragraph("The experiment uses local simulated tools, synthetic policy data, serialized reference execution and five scored attempts. Distribution, real service integration and broader input coverage require additional validation. The benchmark measures executor repair; the live demo additionally exercises model tool selection.")
SimpleDocTemplate(str(TASK / "report.pdf"), pagesize=(612,792), rightMargin=48,leftMargin=48,topMargin=35,bottomMargin=35).build(story)
import pymupdf
pdf = pymupdf.open(TASK / "report.pdf")
assert len(pdf) == 1, "Report exceeds one page"
pdf[0].get_pixmap(matrix=pymupdf.Matrix(1.5,1.5)).save(str(TASK / "artifacts/report-preview.png"))
print("Generated one-page report")
