import json, os

base = os.path.expanduser("~/factory")
hist_path = os.path.join(base, "runs_history.jsonl")
alerts_path = os.path.join(base, "alerts.log")
rep_path = os.path.join(base, "reports", "full_snapshot.txt")

hist_rows = []
if os.path.isfile(hist_path):
    with open(hist_path, "r", encoding="utf-8") as f:
        for ln in f:
            ln = ln.strip()
            if ln:
                hist_rows.append(json.loads(ln))

avg_bundle = 0
if hist_rows:
    avg_bundle = round(sum(r.get("bundle_bytes", 0) for r in hist_rows) / len(hist_rows))

alerts_count = 0
if os.path.isfile(alerts_path):
    with open(alerts_path, "r", encoding="utf-8") as af:
        alerts_count = sum(1 for ln in af if ln.strip())

if os.path.isfile(rep_path):
    with open(rep_path, "r", encoding="utf-8") as rf:
        lines = [
            ln for ln in rf.read().splitlines()
            if not ln.startswith("History Logged Runs: ")
            and not ln.startswith("Average Bundle Bytes: ")
            and not ln.startswith("Alerts Logged: ")
        ]
    lines.append(f"History Logged Runs: {len(hist_rows)}")
    lines.append(f"Average Bundle Bytes: {avg_bundle}")
    lines.append(f"Alerts Logged: {alerts_count}")
    with open(rep_path, "w", encoding="utf-8") as rf:
        rf.write("\n".join(lines) + "\n")
