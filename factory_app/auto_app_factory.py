import json, os, zipfile
from datetime import datetime, timezone

root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
out_dir = os.path.join(root, "out")
os.makedirs(out_dir, exist_ok=True)

state_path = os.path.join(out_dir, "cloud_state.json")
state = {"run": 0}
if os.path.exists(state_path):
    with open(state_path, "r", encoding="utf-8") as f:
        state = json.load(f)

state["run"] = int(state.get("run", 0)) + 1
run_num = state["run"]
ts = datetime.now(timezone.utc).isoformat()

idea_bank = [
    {"slug": "quick_invoice_lite", "tier": "lite", "title": "Quick Invoice Generator", "desc": "Lightweight CLI/web tool to create itemized invoices and export JSON/TXT."},
    {"slug": "habit_streak_lite", "tier": "lite", "title": "Daily Habit Streak Tracker", "desc": "Minimal habit counter with streaks, completion log, and daily summary."},
    {"slug": "pomodoro_focus_lite", "tier": "lite", "title": "Focus Timer & Session Log", "desc": "Timer session tracker with focus blocks, break notes, and totals."},
    {"slug": "expense_split_app", "tier": "complex", "title": "Group Expense & Settlement Engine", "desc": "Multi-member expense ledger, balance calculator, and exportable report."},
    {"slug": "task_queue_runner", "tier": "complex", "title": "Automated Task Queue Runner", "desc": "Job scheduler with priorities, retry status, and execution logs."}
]

idea = idea_bank[(run_num - 1) % len(idea_bank)]
app_slug = idea["slug"]
app_tier = idea["tier"]
app_title = idea["title"]
app_desc = idea["desc"]

app_dir = os.path.join(out_dir, f"app_{run_num}_{app_slug}")
os.makedirs(app_dir, exist_ok=True)

spec = {
    "run": run_num,
    "generated_at": ts,
    "app_slug": app_slug,
    "complexity_tier": app_tier,
    "title": app_title,
    "description": app_desc,
    "entry_point": "app.py",
    "outputs": ["README.md", "spec.json", "app.py"]
}

with open(os.path.join(app_dir, "spec.json"), "w", encoding="utf-8") as f:
    json.dump(spec, f, ensure_ascii=False, indent=2)

with open(os.path.join(app_dir, "README.md"), "w", encoding="utf-8") as f:
    f.write(f"# {app_title}\n\n- **Tier:** `{app_tier}`\n- **Run:** `{run_num}`\n- **Generated:** `{ts}`\n\n{app_desc}\n")

app_code = (
    'def main():\n'
    f'    print("Running {app_title} (run={run_num}, tier={app_tier})")\n\n'
    'if __name__ == "__main__":\n'
    '    main()\n'
)
with open(os.path.join(app_dir, "app.py"), "w", encoding="utf-8") as f:
    f.write(app_code)

zip_path = os.path.join(out_dir, f"generated_app_run_{run_num}.zip")
with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
    for fn in ("spec.json", "README.md", "app.py"):
        zf.write(os.path.join(app_dir, fn), arcname=fn)

state["last_run"] = ts
state["last_app"] = app_slug
state["last_zip"] = os.path.basename(zip_path)
with open(state_path, "w", encoding="utf-8") as f:
    json.dump(state, f, ensure_ascii=False, indent=2)

print(f"Cloud App Generated: run={run_num} | slug={app_slug} | tier={app_tier} | zip={zip_path}")
