#!/data/data/com.termux/files/usr/bin/python
import os
import sys
import requests

API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
if not API_KEY:
    print("Error: GEMINI_API_KEY is not set.", file=sys.stderr)
    sys.exit(1)

if len(sys.argv) < 3:
    print("Usage: python free_bridge.py <output_path> \"<prompt>\" [input_file_path]", file=sys.stderr)
    sys.exit(1)

out_path = sys.argv[1]
prompt = sys.argv[2]
context_text = ""

if len(sys.argv) >= 4 and os.path.isfile(sys.argv[3]):
    with open(sys.argv[3], "r", encoding="utf-8") as f:
        context_text = f.read()

full_prompt = prompt
if context_text:
    full_prompt = f"{prompt}\n\n--- CONTEXT FILE ({sys.argv[3]}) ---\n{context_text}"

headers = {
    "x-goog-api-key": API_KEY,
    "Content-Type": "application/json",
}

payload = {
    "systemInstruction": {
        "parts": [{"text": "Return clean, ready-to-run code or requested output directly without markdown fences unless requested."}]
    },
    "contents": [
        {"role": "user", "parts": [{"text": full_prompt}]}
    ],
}

models_to_try = ["gemini-2.0-flash", "gemini-1.5-flash", "gemini-1.5-pro", "gemini-2.5-flash"]

try:
    list_resp = requests.get(
        "https://generativelanguage.googleapis.com/v1beta/models",
        headers={"x-goog-api-key": API_KEY},
        timeout=30,
    )
    if list_resp.ok:
        available = [
            m.get("name", "").replace("models/", "")
            for m in list_resp.json().get("models", [])
            if "generateContent" in m.get("supportedGenerationMethods", [])
        ]
        prioritized = [m for m in models_to_try if m in available] + [
            m for m in available if "flash" in m or "pro" in m
        ]
        if prioritized:
            models_to_try = list(dict.fromkeys(prioritized))
except Exception:
    pass

last_err = None
data = None
for model_name in models_to_try:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent"
    resp = requests.post(url, headers=headers, json=payload, timeout=90)
    if resp.ok:
        data = resp.json()
        break
    last_err = f"{model_name} -> HTTP {resp.status_code}: {resp.text[:300]}"

if data is None:
    print(f"API call failed: {last_err}", file=sys.stderr)
    sys.exit(1)

candidates = data.get("candidates", [])
parts = candidates[0].get("content", {}).get("parts", []) if candidates else []
result_text = "\n".join(p.get("text", "") for p in parts if "text" in p).strip()

out_dir = os.path.dirname(out_path)
if out_dir:
    os.makedirs(out_dir, exist_ok=True)

with open(out_path, "w", encoding="utf-8") as f:
    f.write(result_text + ("\n" if result_text else ""))

print(f"Saved output to {out_path} ({len(result_text)} chars)")
