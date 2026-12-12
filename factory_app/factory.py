import json, os, shutil, zipfile
from datetime import datetime

base = os.path.expanduser("~/factory")
art_dir = os.path.join(base, "artifacts")
rel_dir = os.path.join(base, "releases")
os.makedirs(art_dir, exist_ok=True)
os.makedirs(rel_dir, exist_ok=True)

state_path = os.path.join(base, "state.json")
state = {"run_count": 0}
if os.path.exists(state_path):
    with open(state_path, "r", encoding="utf-8") as f:
        state = json.load(f)

state["run_count"] = int(state.get("run_count", 0)) + 1
run_num = state["run_count"]
ts = datetime.now().isoformat()

tasks = []
tasks_path = os.path.join(base, "tasks.json")
if os.path.exists(tasks_path):
    with open(tasks_path, "r", encoding="utf-8") as f:
        tasks = json.load(f)

batch_name = f"batch_{run_num}"
print(f"[Stage 1] Prepared {len(tasks)} items in {batch_name}")

created_files = []
for idx, t in enumerate(tasks, start=1):
    fn = f"{batch_name}_{idx}_{t.get('type', 'item')}_{t.get('id', 'task')}.txt"
    fp = os.path.join(art_dir, fn)
    with open(fp, "w", encoding="utf-8") as out:
        out.write(f"Run: {run_num}\nTask: {json.dumps(t, ensure_ascii=False)}\nTime: {ts}\n")
    created_files.append(fp)

print(f"[Stage 2] Processed {len(created_files)} items")

latest_zip = os.path.join(base, "release_latest.zip")
rel_zip = os.path.join(rel_dir, f"release_run_{run_num}.zip")
with zipfile.ZipFile(latest_zip, "w", zipfile.ZIP_DEFLATED) as zf:
    for fp in created_files:
        zf.write(fp, arcname=os.path.basename(fp))

shutil.copy2(latest_zip, rel_zip)
rel_snaps = sorted(
    [os.path.join(rel_dir, x) for x in os.listdir(rel_dir) if x.endswith(".zip")],
    key=os.path.getmtime
)
for old_r in rel_snaps[:-10]:
    os.remove(old_r)

print(f"[Stage 3] Packaged into {latest_zip}")

state["last_run"] = ts
state["last_zip"] = f"releases/release_run_{run_num}.zip"
with open(state_path, "w", encoding="utf-8") as f:
    json.dump(state, f, ensure_ascii=False, indent=2)

zip_bytes = os.path.getsize(latest_zip)
with open(os.path.join(base, "summary.txt"), "w", encoding="utf-8") as sf:
    sf.write(f"Latest Run: {run_num}\n")
    sf.write(f"Latest Zip Bytes: {zip_bytes}\n")
    sf.write(f"Last Entry: run={run_num} | time={ts} | items={len(created_files)} | zip=releases/release_run_{run_num}.zip\n")

with open(os.path.join(base, "manifest.json"), "w", encoding="utf-8") as mf:
    json.dump({"latest_run": run_num, "timestamp": ts, "zip_bytes": zip_bytes}, mf, ensure_ascii=False, indent=2)

with open(os.path.join(base, "history.log"), "a", encoding="utf-8") as hl:
    hl.write(f"run={run_num} | time={ts} | items={len(created_files)} | zip=releases/release_run_{run_num}.zip\n")

with open(os.path.join(base, "pipeline.log"), "a", encoding="utf-8") as pl:
    pl.write(f"[{ts}] [INFO] Pipeline run succeeded\n")

print(f"Done | Total runs: {run_num}")
